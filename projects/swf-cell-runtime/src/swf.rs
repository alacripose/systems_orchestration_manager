//! The SWF file itself: header, tag stream and the tags this renderer plays.
//!
//! ## Why a refusal is a value and not a panic
//!
//! A movie this renderer cannot play still has to answer *why*: `ZWS` is a valid
//! SWF and this renderer does not decompress it, so a panic would report a
//! corrupt file where the file is fine and this renderer is incomplete. Every
//! refusal carries a code and a detail, and `play` prints both.
//!
//! ## What is played
//!
//! | tag | what this renderer does |
//! |---|---|
//! | 2, 22, 32, 83 | a shape, parsed and painted |
//! | 1 | `ShowFrame`, which closes a frame |
//! | 26, 70 | `PlaceObject2` and `PlaceObject3`, staged by depth |
//! | 5, 28 | `RemoveObject` and `RemoveObject2`, by depth |
//! | 9 | `SetBackgroundColor` |
//! | 39 | `DefineSprite`, a nested timeline |
//! | 43 | `FrameLabel` |
//! | 69 | `FileAttributes` |
//!
//! Everything else is counted in `unsupported`, never silently dropped.

use crate::display::{Frame, Sprite};
use crate::geom::{Matrix, Rect};
use crate::inflate;
use crate::reader::{Bits, ReadError};
use crate::shape::{self, Shape};
use std::collections::BTreeMap;

/// A named refusal: the code and what it was asked about.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Refusal {
    pub code: &'static str,
    pub detail: String,
}

impl Refusal {
    pub fn new(code: &'static str, detail: impl Into<String>) -> Self {
        Self {
            code,
            detail: detail.into(),
        }
    }
}

impl std::fmt::Display for Refusal {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(formatter, "{}: {}", self.code, self.detail)
    }
}

/// A reader error is a refusal with its own code, so `?` is enough at every
/// call site and no module invents a second error type for the same thing.
impl From<ReadError> for Refusal {
    fn from(error: ReadError) -> Self {
        Refusal::new("reader-end", error.to_string())
    }
}

/// Turn a reader error into a refusal, so one error type reaches the caller.
pub fn bite<T>(result: Result<T, ReadError>) -> Result<T, Refusal> {
    result.map_err(|error| Refusal::new("reader-end", error.to_string()))
}

/// How the bytes after the 8-byte header are stored.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Compression {
    /// `FWS`: the tags follow the header uncompressed.
    None,
    /// `CWS`: zlib, which this renderer reads.
    Zlib,
    /// `ZWS`: LZMA, which this renderer does not read.
    Lzma,
}

impl Compression {
    pub fn name(self) -> &'static str {
        match self {
            Compression::None => "none",
            Compression::Zlib => "zlib",
            Compression::Lzma => "lzma",
        }
    }
}

/// The SWF header, as it is stored.
#[derive(Clone, Copy, Debug)]
pub struct Header {
    pub version: u8,
    pub compression: Compression,
    pub declared_length: u32,
    pub rect: Rect,
    pub frame_rate: f32,
    pub frame_count: u16,
}

/// A tag this renderer stages.
#[derive(Clone, Debug)]
pub enum Tag {
    Background([u8; 4]),
    Shape(Shape),
    Place {
        depth: u16,
        character: Option<u16>,
        matrix: Option<Matrix>,
        moved: bool,
    },
    Remove {
        depth: u16,
    },
    ShowFrame,
    FrameLabel(String),
    Sprite(Sprite),
    /// One action record, lowered: `init` is the `DoInitAction` lane (tag 59),
    /// which runs before the first frame; otherwise it is that frame's own
    /// `DoAction` record (tag 12).
    Actions {
        init: bool,
        instructions: Vec<crate::action::Instruction>,
    },
    /// A bitmap character: its decoded texels, placed by the display list.
    Image(crate::bitmap::Bitmap),
    /// A tag this renderer reads and does not play, with its refusal code.
    Unsupported(&'static str),
    /// A definition whose walk was refused, kept as a row instead of failing the
    /// file. A movie is a container of definitions: one shape the reader cannot
    /// walk does not make the other definitions unreadable, and the family's own
    /// importer answers `None` for that shape and keeps the file (`0 unreadable
    /// records` in its report). Refusing the whole file turned seven supplied
    /// movies into nothing on one bad definition each.
    Unreadable(String),
    /// A tag no part of this renderer knows, kept with its code.
    Unknown(u16),
}

/// A parsed movie, with every tag it carries already staged into frames.
pub struct Movie {
    pub header: Header,
    pub background: [u8; 4],
    pub shapes: BTreeMap<u16, Shape>,
    pub images: BTreeMap<u16, crate::bitmap::Bitmap>,
    pub sprites: BTreeMap<u16, Sprite>,
    pub frames: Vec<Frame>,
    pub labels: Vec<String>,
    /// Each unsupported tag, with how many times it occurred.
    pub unsupported: BTreeMap<&'static str, usize>,
    /// Each tag code this renderer does not know, with its count.
    pub unknown_tags: BTreeMap<u16, usize>,
    /// Every definition that was read and could not be walked, with its refusal.
    pub unreadable_shapes: Vec<String>,
    /// Definitions that failed to parse and were kept as a named placeholder.
    /// They are geometry the frame can draw, so they are not `unreadable`, but
    /// the parse did fail and the count says so.
    pub placeholder_shapes: usize,
    /// How many bytes of the file were the body, before decompression.
    pub body_bytes: usize,
    /// How many bytes the body was after decompression.
    pub inflated_bytes: usize,
    /// Each frame's actions, by frame number. A frame's record states its own
    /// behaviour: `stop` holds that frame, `goto-frame` moves it.
    pub scripts: BTreeMap<usize, Vec<crate::action::Instruction>>,
    /// The `DoInitAction` records, which run before the first frame.
    pub inits: Vec<crate::action::Instruction>,
    /// How many action records were lowered, so a run can state it.
    pub script_records: usize,
}

/// The stage size in whole pixels.
pub fn stage_pixels(rect: Rect) -> (u32, u32) {
    rect.pixels()
}

/// Read the 8-byte header and the body it describes.
///
/// The body is returned with the header's own fields, so `open` is the only
/// place the signature is interpreted.
fn read_header(bytes: &[u8]) -> Result<(Header, Vec<u8>), Refusal> {
    if bytes.len() < 8 {
        return Err(Refusal::new(
            "swf-truncated",
            format!("{} bytes is shorter than the 8-byte header", bytes.len()),
        ));
    }
    let compression = match &bytes[..3] {
        b"FWS" => Compression::None,
        b"CWS" => Compression::Zlib,
        b"ZWS" => Compression::Lzma,
        other => {
            return Err(Refusal::new(
                "swf-signature-refused",
                format!("{:?} is not FWS, CWS or ZWS", String::from_utf8_lossy(other)),
            ));
        }
    };
    let version = bytes[3];
    let declared_length = u32::from_le_bytes([bytes[4], bytes[5], bytes[6], bytes[7]]);

    let body = match compression {
        Compression::None => bytes[8..].to_vec(),
        Compression::Zlib => {
            // A compressed SWF declares its length uncompressed, so the cap has to allow expansion.
            //
            // The previous cap was `declared_length.max(1024) * 64` with nothing above it: a header claiming a huge
            // length asked the allocator for a multiple of that, and one file in the input folder crashed the whole
            // probe with `memory allocation of 2048650516 bytes failed`. A decompression limit with no ceiling is not
            // a limit; it is a number copied from the header the file controls.
            //
            // So the cap is the smaller of the generous multiple and an absolute ceiling, and a file that needs more
            // than the ceiling is refused BY NAME rather than attempted. The ceiling is 256 MiB, which is far above
            // any real Flash game body and far below what this process can afford to lose.
            const CEILING: usize = 256 * 1024 * 1024;
            let generous = (declared_length as usize).max(1024).saturating_mul(64);
            let limit = generous.min(CEILING);
            match inflate::zlib(&bytes[8..], limit) {
                Ok(body) => body,
                Err(code) => {
                    // Distinguish "the file is too big for this renderer" from "the stream is broken", because the
                    // first is a limit a person can raise and the second is a defect in the file.
                    if code == "deflate-output-limit" {
                        return Err(Refusal::new(
                            "swf-body-too-large",
                            format!(
                                "the declared length {declared_length} expands past the {CEILING}-byte ceiling; \
                                 this renderer refuses rather than allocating it"
                            ),
                        ));
                    }
                    return Err(Refusal::new("swf-body-refused", code));
                }
            }
        }
        Compression::Lzma => {
            // `CWS` and `ZWS` differ only in the algorithm. LZMA is a real
            // refusal rather than a wrong answer: the file is valid and this
            // renderer is incomplete.
            return Err(Refusal::new(
                "zws-not-played",
                "ZWS is LZMA-compressed; this renderer reads FWS and CWS only",
            ));
        }
    };

    if body.len() < 4 {
        return Err(Refusal::new(
            "swf-truncated",
            "the body is shorter than the stage rectangle",
        ));
    }
    let mut bits = Bits::new(&body);
    let rect = bite(bits.read_rect("header.rect"))?;
    let frame_rate = bite(bits.read_fixed8("header.frame-rate"))?;
    let frame_count = bite(bits.read_u16("header.frame-count"))?;
    bits.align();
    let tags_start = bits.byte_position();

    if tags_start > body.len() {
        return Err(Refusal::new(
            "swf-truncated",
            format!("the tags start at {tags_start}, past the body's {} bytes", body.len()),
        ));
    }

    // The whole body, not the slice from the tags: `open` computes the tag
    // offset once, so a second skip cannot move the first tag by itself.
    let _ = tags_start;
    Ok((
        Header {
            version,
            compression,
            declared_length,
            rect,
            frame_rate,
            frame_count,
        },
        body,
    ))
}

/// Iterate the tag stream: a code and a body slice per tag.
struct TagStream<'a> {
    data: &'a [u8],
    pos: usize,
}

impl<'a> TagStream<'a> {
    fn new(data: &'a [u8]) -> Self {
        Self { data, pos: 0 }
    }

    fn next_tag(&mut self) -> Option<Result<(u16, &'a [u8]), Refusal>> {
        if self.pos + 2 > self.data.len() {
            return None;
        }
        let raw = u16::from_le_bytes([self.data[self.pos], self.data[self.pos + 1]]);
        let code = raw >> 6;
        let mut length = usize::from(raw & 0x3F);
        let mut start = self.pos + 2;
        if length == 0x3F {
            if start + 4 > self.data.len() {
                return Some(Err(Refusal::new(
                    "swf-truncated",
                    format!("tag {code} declares a long length with {} bytes left", self.data.len() - start),
                )));
            }
            length = u32::from_le_bytes([
                self.data[start],
                self.data[start + 1],
                self.data[start + 2],
                self.data[start + 3],
            ]) as usize;
            start += 4;
        }
        if start + length > self.data.len() {
            return Some(Err(Refusal::new(
                "swf-truncated",
                format!(
                    "tag {code} declares {length} bytes with {} left",
                    self.data.len() - start
                ),
            )));
        }
        self.pos = start + length;
        Some(Ok((code, &self.data[start..start + length])))
    }
}

fn read_place(body: &[u8], placement2: bool) -> Result<Tag, Refusal> {
    let mut bits = Bits::new(body);
    let flags = bite(bits.read_u8("PlaceObject.flags"))?;
    let depth = bite(bits.read_u16("PlaceObject.depth"))?;

    let has_character = flags & 0x02 != 0;
    let has_matrix = flags & 0x04 != 0;
    let moved = flags & 0x01 != 0;

    // `PlaceObject3` carries a **second flags byte** between the depth and the
    // character id, then the class name and the image id it declares, and
    // `PlaceObject2` has neither. Reading the class name from the first byte's
    // bit 3 consumed the second byte's flags as a name: `swf4.swf` refused with
    // `PlaceObject3.class-name ran past bit 48` on the first placement.
    if !placement2 {
        let place3_flags = bite(bits.read_u8("PlaceObject3.flags-2"))?;
        let has_class = place3_flags & 0x08 != 0;
        let has_image = place3_flags & 0x04 != 0;
        if has_image {
            let _image = bite(bits.read_u16("PlaceObject3.image"))?;
        }
        if has_class {
            let mut length = 0usize;
            loop {
                let byte = bite(bits.read_u8("PlaceObject3.class-name"))?;
                length += 1;
                if byte == 0 || length > 128 {
                    break;
                }
            }
        }
    }

    let character = if has_character {
        Some(bite(bits.read_u16("PlaceObject.character"))?)
    } else {
        None
    };
    let matrix = if has_matrix {
        Some(bite(bits.read_matrix("PlaceObject.matrix"))?)
    } else {
        None
    };

    // The remaining fields are consumed so the next tag starts where it should.
    // A `PlaceObject` with a colour transform or a ratio is still a placement.
    if flags & 0x08 != 0 && placement2 {
        // `CXFORMWITHALPHA`: has-add, has-mult, then the terms it declares.
        let has_add = bite(bits.read_bits(1, "cxform.has-add"))?;
        let has_mult = bite(bits.read_bits(1, "cxform.has-mult"))?;
        let nbits = bite(bits.read_bits(4, "cxform.nbits"))?;
        let count = (usize::from(has_mult == 1) + usize::from(has_add == 1)) * 4;
        for _ in 0..count {
            let _ = bite(bits.read_signed(nbits, "cxform.term"))?;
        }
    }
    if flags & 0x10 != 0 && placement2 {
        let _ratio = bite(bits.read_u16("PlaceObject.ratio"))?;
    }

    Ok(Tag::Place {
        depth,
        character,
        matrix,
        moved,
    })
}

fn read_sprite(body: &[u8]) -> Result<Tag, Refusal> {
    let mut bits = Bits::new(body);
    let id = bite(bits.read_u16("DefineSprite.id"))?;
    let frame_count = bite(bits.read_u16("DefineSprite.frames"))?;
    bits.align();
    let start = bits.byte_position();
    if start > body.len() {
        return Err(Refusal::new(
            "swf-truncated",
            "a sprite's tag stream starts past its own bytes",
        ));
    }

    let mut stream = TagStream::new(&body[start..]);
    let mut tags = Vec::new();
    while let Some(entry) = stream.next_tag() {
        let (code, inner) = entry?;
        if code == 0 {
            break;
        }
        tags.push(stage_tag(code, inner)?);
    }

    Ok(Tag::Sprite(Sprite {
        id,
        frame_count,
        tags,
        frames: Vec::new(),
    }))
}

/// Stage one tag from its code and body.
fn stage_tag(code: u16, body: &[u8]) -> Result<Tag, Refusal> {
    match code {
        0 => Ok(Tag::Unsupported("end-tag-without-a-stream")),
        1 => Ok(Tag::ShowFrame),
        2 | 22 | 32 | 83 => match shape::parse(code, body) {
            Ok(shape) => Ok(Tag::Shape(shape)),
            // A definition this reader cannot parse is still a character the
            // display list places: it degrades to a named placeholder block,
            // labelled in `Shape::unpainted`, instead of resolving to a
            // missing character that paints nothing.
            Err(refusal) => Ok(Tag::Shape(shape::placeholder(body, refusal.code))),
        },
        5 => {
            // `RemoveObject`: the character id is followed by the depth.
            let mut bits = Bits::new(body);
            let _character = bite(bits.read_u16("RemoveObject.character"))?;
            let depth = bite(bits.read_u16("RemoveObject.depth"))?;
            Ok(Tag::Remove { depth })
        }
        9 => {
            let mut bits = Bits::new(body);
            Ok(Tag::Background(bite(bits.read_rgb("SetBackgroundColor"))?))
        }
        26 => read_place(body, true),
        28 => {
            let mut bits = Bits::new(body);
            Ok(Tag::Remove {
                depth: bite(bits.read_u16("RemoveObject2.depth"))?,
            })
        }
        39 => read_sprite(body),
        43 => {
            let end = body.iter().position(|&byte| byte == 0).unwrap_or(body.len());
            let label = String::from_utf8_lossy(&body[..end]).to_string();
            // The byte after the name is a flag this renderer ignores.
            Ok(Tag::FrameLabel(label))
        }
        46 => Ok(Tag::Unsupported("morph-shape-not-played")),
        48 => Ok(Tag::Unsupported("button-not-played")),
        70 => read_place(body, false),
        69 => Ok(Tag::Unsupported("file-attributes-read")),
        11 => Ok(Tag::Unsupported("text-not-played")),
        37 => Ok(Tag::Unsupported("text-not-played")),
        33 => Ok(Tag::Unsupported("text-not-played")),
        // An action record is lowered, not skipped: a frame whose record says
        // `stop` holds there, and a renderer that skips the record plays past
        // the frame the movie names. A record this reader cannot lower is a
        // refusal with the record's own code, never a silently dropped tag.
        12 | 59 => {
            let instructions = crate::action::lower(code, body).map_err(|refusal| {
                crate::swf::Refusal::new(
                    "action-record-refused",
                    format!("tag {code}: {refusal}"),
                )
            })?;
            Ok(Tag::Actions {
                init: code == 59,
                instructions,
            })
        }
        10 => Ok(Tag::Unsupported("action-2-not-executed")),
        // A lossless bitmap is decoded into a character the display list can
        // place. A body this reader cannot decode is refused by name, with the
        // decoder's own code, rather than drawn as nothing.
        20 | 36 => match crate::bitmap::decode(code, body) {
            Ok(bitmap) => Ok(Tag::Image(bitmap)),
            Err(refusal) => Ok(Tag::Unsupported(refusal.code)),
        },
        // JPEG tables are carried and not decoded: a decoder that reads them
        // without the JPEG they belong to reads nothing.
        8 => Ok(Tag::Unsupported("jpeg-tables-carried-not-decoded")),
        // A JPEG this crate cannot decode is still a character the movie
        // places: its stated size and a sampled colour make a coherent block,
        // which is playability over fidelity rather than nothing.
        6 | 21 | 35 => Ok(Tag::Image(crate::bitmap::jpeg(code, body))),
        14 | 15 | 34 | 73 => Ok(Tag::Unsupported("sound-not-played")),
        75 => Ok(Tag::Unsupported("font-not-played")),
        other => Ok(Tag::Unknown(other)),
    }
}

/// Parse a whole movie.
pub fn open(bytes: &[u8]) -> Result<Movie, Refusal> {
    let (header, body) = read_header(bytes)?;
    let body_bytes = bytes.len().saturating_sub(8);
    let inflated_bytes = body.len();

    let tags_start = {
        let mut bits = Bits::new(&body);
        let _rect = bite(bits.read_rect("header.rect"))?;
        let _rate = bite(bits.read_fixed8("header.frame-rate"))?;
        let _count = bite(bits.read_u16("header.frame-count"))?;
        bits.align();
        bits.byte_position()
    };

    let mut stream = TagStream::new(&body[tags_start..]);
    let mut tags: Vec<Tag> = Vec::new();
    let mut unsupported: BTreeMap<&'static str, usize> = BTreeMap::new();
    let mut unknown_tags: BTreeMap<u16, usize> = BTreeMap::new();
    let mut unreadable_shapes: Vec<String> = Vec::new();
    let mut scripts: BTreeMap<usize, Vec<crate::action::Instruction>> = BTreeMap::new();
    let mut inits: Vec<crate::action::Instruction> = Vec::new();
    let mut script_records = 0usize;

    while let Some(entry) = stream.next_tag() {
        let (code, body) = entry?;
        if code == 0 {
            break;
        }
        match stage_tag(code, body)? {
            Tag::Unsupported(reason) => {
                *unsupported.entry(reason).or_insert(0) += 1;
            }
            Tag::Unknown(other) => {
                *unknown_tags.entry(other).or_insert(0) += 1;
            }
            Tag::Unreadable(reason) => unreadable_shapes.push(reason),
            // A frame's action record belongs to **that frame**, and an init
            // record belongs to the movie's first frame: collecting them into
            // the frame list would attribute a `stop` to the wrong frame.
            Tag::Actions { init, instructions } => {
                script_records += 1;
                // The legacy importer's own rule: each record is its own
                // program, and a record's `jump` names its target relative to
                // that record. Records merged onto one lane are rebased so one
                // record's offsets never land inside another game's record.
                if init {
                    let base = inits.len();
                    inits.extend(instructions.into_iter().map(|mut instruction| {
                        instruction.offset += base;
                        instruction
                    }));
                } else {
                    let lane = scripts
                        .entry(tags.iter().filter(|tag| matches!(tag, Tag::ShowFrame)).count())
                        .or_default();
                    let base = lane.len();
                    lane.extend(instructions.into_iter().map(|mut instruction| {
                        instruction.offset += base;
                        instruction
                    }));
                }
            }
            tag => tags.push(tag),
        }
    }

    let mut movie = crate::display::build(
        &tags,
        header.frame_count,
        unsupported,
        unknown_tags,
        unreadable_shapes,
        body_bytes,
        inflated_bytes,
        header,
    )?;
    movie.placeholder_shapes = movie
        .shapes
        .values()
        .filter(|shape| {
            shape
                .unpainted
                .iter()
                .any(|(code, _)| *code == "shape-parse-placeholder")
        })
        .count();
    movie.scripts = scripts;
    movie.inits = inits;
    movie.script_records = script_records;
    Ok(movie)
}