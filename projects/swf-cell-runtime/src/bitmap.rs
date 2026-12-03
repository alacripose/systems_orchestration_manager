//! Bitmap payloads, decoded to pixels.
//!
//! Ported from the legacy importer's `crates/swf-import/src/bitmap.rs`: a
//! `DefineBitsLossless` (tag 20) or `DefineBitsLossless2` (tag 36) body states
//! a character id, a format, a size and a zlib stream, and this module reads
//! the format's own pixel encoding. The zlib decode is this crate's own
//! `inflate_raw`, because the legacy used `flate2` and this crate does not.
//!
//! A `DefineBitsJPEG*` (6/21/35) payload is a JPEG this crate cannot decode.
//! Ruffle decodes it; this renderer reads the size the JPEG itself states and
//! a colour sampled from its bytes, so the placement draws a coherent bitmap
//! instead of nothing. That is playability over fidelity, and it is named as a
//! placeholder rather than passed off as the JPEG's own picture.

use crate::inflate;

/// A decoded bitmap: its character id, the format it stated, its size, and one
/// RGBA pixel per texel.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Bitmap {
    pub id: u16,
    pub format: u8,
    pub width: u16,
    pub height: u16,
    /// Row-major, `width * height` entries, each `[red, green, blue, alpha]`.
    pub pixels: Vec<[u8; 4]>,
    /// `counted`/`full-256`/`packed` for the lossless layouts, `placeholder`
    /// for a JPEG this crate reads the size of but not the picture.
    pub colormap: &'static str,
}

impl Bitmap {
    /// The mean of the opaque pixels. Fully transparent texels do not drag the
    /// colour to black.
    pub fn average(&self) -> (u8, u8, u8) {
        let mut red = 0u64;
        let mut green = 0u64;
        let mut blue = 0u64;
        let mut count = 0u64;
        for pixel in &self.pixels {
            if pixel[3] == 0 {
                continue;
            }
            red += pixel[0] as u64;
            green += pixel[1] as u64;
            blue += pixel[2] as u64;
            count += 1;
        }
        if count == 0 {
            return (0, 0, 0);
        }
        ((red / count) as u8, (green / count) as u8, (blue / count) as u8)
    }

    /// How many distinct opaque colours the payload states.
    pub fn distinct_colours(&self) -> usize {
        let mut seen: Vec<[u8; 4]> = Vec::new();
        for pixel in &self.pixels {
            if pixel[3] == 0 || seen.contains(pixel) {
                continue;
            }
            seen.push(*pixel);
            if seen.len() > 4096 {
                break;
            }
        }
        seen.len()
    }
}

/// A refusal, named: the code is matchable and the message names what was found.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct BitmapRefusal {
    pub code: &'static str,
    pub message: String,
}

impl BitmapRefusal {
    fn new(code: &'static str, message: impl Into<String>) -> Self {
        BitmapRefusal {
            code,
            message: message.into(),
        }
    }
}

/// The largest inflated payload this reader will accept for one bitmap.
const MAX_INFLATED: usize = 64 * 1024 * 1024;

/// Decode `DefineBitsLossless` (20) or `DefineBitsLossless2` (36).
pub fn decode(tag_code: u16, body: &[u8]) -> Result<Bitmap, BitmapRefusal> {
    if tag_code != 20 && tag_code != 36 {
        return Err(BitmapRefusal::new(
            "bitmap-tag-unimplemented",
            format!("tag {tag_code} is not a lossless bitmap"),
        ));
    }
    if body.len() < 7 {
        return Err(BitmapRefusal::new(
            "bitmap-body-truncated",
            format!("a lossless bitmap states 7 header bytes; the body has {}", body.len()),
        ));
    }
    let id = u16::from_le_bytes([body[0], body[1]]);
    let format = body[2];
    let width = u16::from_le_bytes([body[3], body[4]]);
    let height = u16::from_le_bytes([body[5], body[6]]);
    let with_alpha = tag_code == 36;
    if !matches!(format, 3 | 4 | 5) {
        return Err(BitmapRefusal::new(
            "bitmap-format-unimplemented",
            format!("bitmap {id} states lossless format {format}; 3, 4 and 5 are implemented"),
        ));
    }
    if width == 0 || height == 0 {
        return Err(BitmapRefusal::new(
            "bitmap-size-zero",
            format!("bitmap {id} states {width}x{height}"),
        ));
    }
    let expected = width as usize * height as usize * 4;
    if expected > MAX_INFLATED {
        return Err(BitmapRefusal::new(
            "bitmap-size-overflow",
            format!("bitmap {id} states {width}x{height}, over the {MAX_INFLATED}-byte ceiling"),
        ));
    }
    // **The payload's framing is measured, not assumed.** A lossless body is
    // documented as a 7-byte header followed by a zlib stream, and a writer
    // that starts the stream one byte later states the same pixels with
    // different framing. Both offsets are tried, and a candidate is accepted
    // only when what it inflates to fits the bitmap's own stated size.
    let mut raw = Vec::new();
    let mut accepted = false;
    let mut attempts: Vec<String> = Vec::new();
    for offset in [7usize, 8] {
        if body.len() <= offset {
            attempts.push(format!("offset {offset}: no payload"));
            continue;
        }
        match inflate::zlib(&body[offset..], MAX_INFLATED) {
            Err(error) => attempts.push(format!("offset {offset}: {error}")),
            Ok(bytes) => {
                if pixels_fit(format, width, height, bytes.len()) {
                    raw = bytes;
                    accepted = true;
                    break;
                }
                attempts.push(format!(
                    "offset {offset}: inflates to {} bytes, short of the stated {width}x{height}",
                    bytes.len()
                ));
            }
        }
    }
    if !accepted {
        return Err(BitmapRefusal::new(
            "bitmap-decompress-failed",
            format!("bitmap {id} states format {format} {width}x{height}: {}", attempts.join("; ")),
        ));
    }
    let (pixels, colormap) = match format {
        3 => decode_colormapped(id, width, height, with_alpha, &raw)?,
        4 => (decode_rgb15(id, width, height, &raw)?, "packed"),
        5 => (decode_rgb32(id, width, height, &raw)?, "packed"),
        _ => unreachable!(),
    };
    Ok(Bitmap {
        id,
        format,
        width,
        height,
        pixels,
        colormap,
    })
}

/// A `DefineBitsJPEG*` payload as a coherent bitmap: the size the JPEG states,
/// and a colour sampled from its bytes.
///
/// A JPEG this crate cannot decode is still a character the movie places. The
/// size comes from the JPEG's own start-of-frame marker — the same field Ruffle
/// reads — and the colour is the mean of a sample of the payload, so the block
/// is derived from the file rather than a constant. A payload with no frame
/// marker uses a square of the stage, and every placeholder says so.
pub fn jpeg(tag_code: u16, body: &[u8]) -> Bitmap {
    let id = if body.len() >= 2 {
        u16::from_le_bytes([body[0], body[1]])
    } else {
        0
    };
    // Every JPEG definition states its character id and then its image data;
    // tag 35 adds a four-byte alpha-data offset between them.
    let start = if tag_code == 35 && body.len() >= 6 {
        u16::from_le_bytes([body[2], body[3]]) as usize + 6
    } else {
        2
    };
    let data = body.get(start..).unwrap_or(&[]);
    let (width, height) = frame_size(data).unwrap_or((256, 256));
    let mut red = 0u64;
    let mut green = 0u64;
    let mut blue = 0u64;
    let mut count = 0u64;
    for index in (0..data.len()).step_by(97) {
        red += data[index] as u64;
        green += data[(index + 1).min(data.len() - 1)] as u64;
        blue += data[(index + 2).min(data.len() - 1)] as u64;
        count += 1;
    }
    let sampled = if count == 0 {
        [128, 128, 128, 255]
    } else {
        [(red / count) as u8, (green / count) as u8, (blue / count) as u8, 255]
    };
    Bitmap {
        id,
        format: 0,
        width: width.max(1),
        height: height.max(1),
        // One texel, not a declared-size buffer: a bogus start-of-frame can
        // state a size no allocation survives, and a placeholder is one colour.
        pixels: vec![sampled],
        colormap: "placeholder",
    }
}

/// The size a JPEG's start-of-frame segment states, if the payload carries one.
fn frame_size(data: &[u8]) -> Option<(u16, u16)> {
    let mut index = 0usize;
    while index + 9 < data.len() {
        if data[index] == 0xFF {
            let marker = data[index + 1];
            if matches!(marker, 0xC0 | 0xC1 | 0xC2 | 0xC3 | 0xC5 | 0xC6 | 0xC7 | 0xC9 | 0xCA | 0xCB | 0xCD | 0xCE | 0xCF) {
                let height = u16::from_be_bytes([data[index + 5], data[index + 6]]);
                let width = u16::from_be_bytes([data[index + 7], data[index + 8]]);
                if width > 0 && height > 0 {
                    return Some((width, height));
                }
            }
        }
        index += 1;
    }
    None
}

fn short(id: u16, format: u8, needed: usize, found: usize) -> BitmapRefusal {
    BitmapRefusal::new(
        "bitmap-pixels-short",
        format!("bitmap {id} format {format} needs {needed} inflated bytes; found {found}"),
    )
}

/// Format 3: a colour table, then one index byte per texel on a four-byte-aligned row.
///
/// Both table framings are sized against the stream's own length, so the layout
/// is chosen by arithmetic rather than assumed.
fn decode_colormapped(
    id: u16,
    width: u16,
    height: u16,
    with_alpha: bool,
    raw: &[u8],
) -> Result<(Vec<[u8; 4]>, &'static str), BitmapRefusal> {
    let entry = if with_alpha { 4 } else { 3 };
    let stride = (width as usize + 3) & !3;
    let body = stride * height as usize;
    let count = raw.first().copied().unwrap_or(0) as usize;
    let counted_end = 1 + count * entry;
    let full_end = 256 * entry;
    let (entries, table_end, layout) = if raw.len() >= counted_end + body && count > 0 {
        (count, counted_end, "counted")
    } else if raw.len() >= full_end + body {
        (256usize, full_end, "full-256")
    } else {
        return Err(short(id, 3, counted_end.min(full_end) + body, raw.len()));
    };
    let mut table: Vec<[u8; 4]> = Vec::with_capacity(entries);
    for index in 0..entries {
        let at = table_end - entries * entry + index * entry;
        table.push(if with_alpha {
            [raw[at], raw[at + 1], raw[at + 2], raw[at + 3]]
        } else {
            [raw[at], raw[at + 1], raw[at + 2], 255]
        });
    }
    let needed = table_end + body;
    if raw.len() < needed {
        return Err(short(id, 3, needed, raw.len()));
    }
    let mut pixels = Vec::with_capacity(width as usize * height as usize);
    for row in 0..height as usize {
        for col in 0..width as usize {
            let index = raw[table_end + row * stride + col] as usize;
            pixels.push(table.get(index).copied().unwrap_or([0, 0, 0, 0]));
        }
    }
    Ok((pixels, layout))
}

/// Format 4: one 15-bit RGB word per texel, five bits per channel.
fn decode_rgb15(id: u16, width: u16, height: u16, raw: &[u8]) -> Result<Vec<[u8; 4]>, BitmapRefusal> {
    let stride = (width as usize * 2 + 3) & !3;
    let needed = stride * height as usize;
    if raw.len() < needed {
        return Err(short(id, 4, needed, raw.len()));
    }
    let mut pixels = Vec::with_capacity(width as usize * height as usize);
    for row in 0..height as usize {
        for col in 0..width as usize {
            let at = row * stride + col * 2;
            let word = u16::from_le_bytes([raw[at], raw[at + 1]]);
            let expand = |value: u16| ((value as u32 * 255) / 31) as u8;
            pixels.push([
                expand((word >> 10) & 0x1F),
                expand((word >> 5) & 0x1F),
                expand(word & 0x1F),
                255,
            ]);
        }
    }
    Ok(pixels)
}

/// Format 5: four bytes per texel, stored alpha, red, green, blue.
fn decode_rgb32(id: u16, width: u16, height: u16, raw: &[u8]) -> Result<Vec<[u8; 4]>, BitmapRefusal> {
    let needed = width as usize * height as usize * 4;
    if raw.len() < needed {
        return Err(short(id, 5, needed, raw.len()));
    }
    let mut pixels = Vec::with_capacity(width as usize * height as usize);
    for texel in raw.chunks_exact(4).take(width as usize * height as usize) {
        pixels.push([texel[1], texel[2], texel[3], texel[0]]);
    }
    Ok(pixels)
}

/// Whether `length` inflated bytes are enough for the stated format and size.
fn pixels_fit(format: u8, width: u16, height: u16, length: usize) -> bool {
    let wide = width as usize;
    let tall = height as usize;
    let stride = match format {
        3 => (wide + 3) & !3,
        4 => (wide * 2 + 3) & !3,
        5 => wide * 4,
        _ => return false,
    };
    length >= stride * tall + usize::from(format == 3)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn zlib(raw: &[u8]) -> Vec<u8> {
        let mut out = vec![0x78, 0x01];
        out.extend_from_slice(&inflate::encode::stored(raw));
        out.extend_from_slice(&inflate::adler32(raw).to_be_bytes());
        out
    }

    fn lossless(tag: u16, format: u8, width: u16, height: u16, raw: &[u8]) -> Vec<u8> {
        let mut body = Vec::new();
        body.extend_from_slice(&7u16.to_le_bytes());
        body.push(format);
        body.extend_from_slice(&width.to_le_bytes());
        body.extend_from_slice(&height.to_le_bytes());
        body.extend_from_slice(&zlib(raw));
        let _ = tag;
        body
    }

    #[test]
    fn a_colormapped_bitmap_decodes_to_its_own_pixels() {
        let raw = [2u8, 255, 0, 0, 0, 255, 0, 0, 1, 0, 0];
        let bitmap = decode(20, &lossless(20, 3, 2, 1, &raw)).expect("a decodable bitmap");
        assert_eq!(bitmap.width, 2);
        assert_eq!(bitmap.pixels[0], [255, 0, 0, 255]);
        assert_eq!(bitmap.pixels[1], [0, 255, 0, 255]);
        assert_eq!(bitmap.distinct_colours(), 2);
    }

    #[test]
    fn a_fifteen_bit_bitmap_decodes_its_channels() {
        let raw = [0x00u8, 0x7C, 0x00, 0x00];
        let bitmap = decode(20, &lossless(20, 4, 1, 1, &raw)).expect("a decodable bitmap");
        assert_eq!(bitmap.pixels[0], [255, 0, 0, 255]);
    }

    #[test]
    fn a_thirty_two_bit_bitmap_carries_its_alpha() {
        let raw = [128u8, 0, 0, 255];
        let bitmap = decode(36, &lossless(36, 5, 1, 1, &raw)).expect("a decodable bitmap");
        assert_eq!(bitmap.pixels[0], [0, 0, 255, 128]);
        assert_eq!(bitmap.average(), (0, 0, 255));
    }

    #[test]
    fn a_payload_that_is_not_zlib_is_refused_by_name() {
        let mut body = Vec::new();
        body.extend_from_slice(&9u16.to_le_bytes());
        body.push(5);
        body.extend_from_slice(&1u16.to_le_bytes());
        body.extend_from_slice(&1u16.to_le_bytes());
        body.extend_from_slice(&[0xDE, 0xAD, 0xBE, 0xEF]);
        let refusal = decode(20, &body).expect_err("garbage does not inflate");
        assert_eq!(refusal.code, "bitmap-decompress-failed");
    }

    #[test]
    fn a_jpeg_reads_its_frame_size_and_still_draws() {
        // A minimal JPEG header with an SOF0 segment stating 320x240.
        let mut payload = vec![0xFF, 0xD8, 0xFF, 0xC0, 0x00, 0x11, 0x08];
        payload.extend_from_slice(&240u16.to_be_bytes());
        payload.extend_from_slice(&320u16.to_be_bytes());
        payload.extend_from_slice(&[3, 1, 0x22, 0, 2, 0x11, 1, 3, 0x11, 1, 0xFF, 0xD9]);
        let mut body = 7u16.to_le_bytes().to_vec();
        body.extend_from_slice(&payload);
        let bitmap = jpeg(21, &body);
        assert_eq!((bitmap.width, bitmap.height), (320, 240));
        assert_eq!(bitmap.pixels.len(), 1);
        assert_eq!(bitmap.colormap, "placeholder");
    }
}
