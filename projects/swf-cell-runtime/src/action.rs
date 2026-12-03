//! AVM1 action records: the opcodes this renderer decodes, with the family's
//! names, and the frame each record carries.
//!
//! This lane is brought forward from the family's legacy importer
//! (`testport1/crates/swf-import/src/avm1.rs`), which lowers a record's bytes
//! into instructions and **refuses by name** what it cannot read: an unknown
//! opcode, a truncated field, or a push whose framing does not add up. A
//! movie's record states its behaviour in these actions — `stop`, `play`,
//! `next-frame`, `goto-frame` — and a renderer that ignores them plays a movie
//! whose own timeline says it is stopped.
//!
//! ## The record's framing
//!
//! An action at `0x80` or above states its own length in a `u16` field, so its
//! payload is exactly that many bytes; the family's own table and the SWF
//! format agree on this and a record that ends before its length is refused.
//! An action below `0x80` that carries a name (`get-variable`, `set-variable`,
//! `trace`, `define-local`, …) states that name inline, ending at a zero byte.
//! A code the table names and this reader cannot frame is a refusal with its
//! byte offset, never a guess: reading a length for a name record turns the
//! name into opcodes, and reading a name for a length record runs the record
//! into the next one.
//!
//! ## Where the family's table disagrees with the format
//!
//! Three entries in the family's legacy table sit one code away from the SWF
//! format: it names `0x85` `constant-pool`, `0x87` `set-target` and `0x88`
//! `goto-label`, while the format states `0x85` `wait-for-frame-2`, `0x87`
//! `store-register` and `0x88` `constant-pool`. This reader keeps the format's
//! names for those three, because a misnamed record is worse than a missing
//! one, and the disagreement is recorded in the devkit's evidence
//! (`orchestration-devkit/evidence/swf-cell-runtime.jsonl`,
//! `family-table-shifted`) rather than being silently adopted either way.
//! Where the two tables agree — every opcode below `0x80`, `0x9b`, `0x83`,
//! `0x8a`, `0x60`–`0x65` — both names are the same and this reader uses them.

/// The opcodes this reader decodes, with the family's names. A code outside
/// this table is refused `action-opcode-refused` with its number and its byte
/// offset, never skipped: skipping it would put every instruction after it at
/// the record's wrong offset.
pub const DECODED: &[(u8, &str)] = &[
    (0x00, "end"),
    (0x04, "next-frame"),
    (0x05, "prev-frame"),
    (0x06, "play"),
    (0x07, "stop"),
    (0x0a, "add"),
    (0x0b, "subtract"),
    (0x0c, "multiply"),
    (0x0d, "divide"),
    (0x0e, "equals"),
    (0x0f, "less"),
    (0x10, "and"),
    (0x11, "or"),
    (0x12, "not"),
    (0x17, "pop"),
    (0x18, "to-integer"),
    (0x1c, "get-variable"),
    (0x1d, "set-variable"),
    (0x20, "set-target-2"),
    (0x21, "string-add"),
    (0x22, "get-property"),
    (0x23, "set-property"),
    (0x26, "trace"),
    (0x3a, "delete"),
    (0x3c, "define-local"),
    (0x3d, "call-function"),
    (0x3e, "return"),
    (0x3f, "modulo"),
    (0x40, "new-object"),
    (0x44, "typeof"),
    (0x45, "target-path"),
    (0x47, "add-2"),
    (0x48, "less-2"),
    (0x49, "equals-2"),
    (0x4a, "to-number"),
    (0x4b, "to-string"),
    (0x4c, "push-duplicate"),
    (0x4d, "stack-swap"),
    (0x4e, "get-member"),
    (0x4f, "set-member"),
    (0x50, "increment"),
    (0x51, "decrement"),
    (0x52, "call-method"),
    (0x53, "new-method"),
    (0x60, "bit-and"),
    (0x61, "bit-or"),
    (0x62, "bit-xor"),
    (0x63, "bit-lshift"),
    (0x64, "bit-rshift"),
    (0x65, "bit-urshift"),
    (0x66, "strict-equals"),
    (0x67, "greater"),
    (0x81, "goto-frame"),
    // The format names 0x83 `get-url`, `0x85` `wait-for-frame-2`, `0x87`
    // `store-register` and `0x88` `constant-pool`; the family's legacy table
    // names 0x83 `get-url` too, so it is here.
    (0x83, "get-url"),
    (0x85, "wait-for-frame-2"),
    (0x87, "store-register"),
    (0x88, "constant-pool"),
    (0x8a, "wait-for-frame"),
    (0x8b, "set-target"),
    (0x8c, "goto-label"),
    (0x96, "push"),
    (0x99, "jump"),
    (0x9b, "define-function"),
    (0x9d, "if"),
    (0x9e, "call"),
    (0x9f, "goto-frame-2"),
];

pub fn name_of(code: u8) -> Option<&'static str> {
    DECODED
        .iter()
        .find(|(id, _)| *id == code)
        .map(|(_, name)| *name)
}

/// One decoded instruction: its opcode, its name, and its payload exactly as
/// the file states it. The payload is kept, not interpreted.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Instruction {
    pub code: u8,
    pub name: &'static str,
    pub payload: Vec<u8>,
    /// This instruction's byte offset in its record. A `jump` and an `if`
    /// state their target relative to the record, so an executor that walked
    /// instruction indices instead landed in the wrong instruction.
    pub offset: usize,
}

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

/// A name operand the format states inline, ending at a zero byte. These are
/// the ones this reader can state from the format: a variable, a property, a
/// trace, a local definition or a member.
fn string_operand(code: u8) -> bool {
    matches!(
        code,
        0x1c | 0x1d | 0x22 | 0x23 | 0x26 | 0x3c | 0x4e | 0x4f
    )
}

/// A code the table names whose operand framing this reader does not hold.
///
/// `delete`, `new-object`, `call-method` and `new-method` state their operands
/// with a shape this reader cannot state from the format (a string, an
/// argument count, or both). Guessing a framing desynchronises the record —
/// the guess becomes an opcode and every instruction after it is at the wrong
/// byte — so the refusal is by name and by offset instead.
fn operand_framing_unstated(code: u8) -> bool {
    matches!(code, 0x3a | 0x40 | 0x52 | 0x53)
}

/// Lower one `DoAction` (12) or `DoInitAction` (59) record.
pub fn lower(tag: u16, record: &[u8]) -> Result<Vec<Instruction>, Refusal> {
    // `DoInitAction` states a character before its actions, so its stream
    // starts at byte 2: reading it from byte 0 turns an id into an opcode.
    let mut at = if tag == 59 {
        if record.len() < 2 {
            return Err(Refusal::new(
                "action-record-truncated",
                "a DoInitAction record ends before its character id",
            ));
        }
        2
    } else {
        0
    };

    let mut out = Vec::new();
    while at < record.len() {
        let start = at;
        let code = record[at];
        at += 1;
        let name = match name_of(code) {
            Some(name) => name,
            None => {
                return Err(Refusal::new(
                    "action-opcode-refused",
                    format!(
                        "opcode {code:#04x} at byte {start} is not an action this reader decodes; \
                         the record starts {}",
                        hex(&record[..record.len().min(48)])
                    ),
                ));
            }
        };

        if code == 0x00 {
            out.push(Instruction {
                code,
                name,
                payload: Vec::new(),
                offset: start,
            });
            break;
        }

        let payload = if code >= 0x80 {
            // A record that states its own length: two bytes, then exactly
            // that many bytes of payload.
            if at + 2 > record.len() {
                return Err(Refusal::new(
                    "action-record-truncated",
                    format!("{name} at byte {start} has no length field"),
                ));
            }
            let length = u16::from_le_bytes([record[at], record[at + 1]]) as usize;
            let payload_start = at + 2;
            let end = payload_start + length;
            if end > record.len() {
                return Err(Refusal::new(
                    "action-record-truncated",
                    format!(
                        "{name} at byte {start} declares {length} byte(s), {} remain",
                        record.len().saturating_sub(payload_start)
                    ),
                ));
            }
            at = end;
            record[payload_start..end].to_vec()
        } else if operand_framing_unstated(code) {
            return Err(Refusal::new(
                "action-operand-refused",
                format!(
                    "{name} at byte {start} states an operand framing this reader does not hold"
                ),
            ));
        } else if string_operand(code) {
            let mut end = at;
            while end < record.len() && record[end] != 0 {
                end += 1;
            }
            if end >= record.len() {
                return Err(Refusal::new(
                    "action-string-truncated",
                    format!("{name} at byte {start} ends before its string"),
                ));
            }
            let payload = record[at..end].to_vec();
            at = end + 1;
            payload
        } else {
            Vec::new()
        };

        // `push` states its values inline, so its framing is walked here
        // rather than trusted: a truncated value is a refusal with its byte
        // offset.
        if code == 0x96 {
            pushes(&payload, start)?;
        }
        out.push(Instruction {
            code,
            name,
            payload,
            offset: start,
        });
    }
    Ok(out)
}

/// Walk a push payload's values: type 0 is a zero-terminated string, the rest
/// have fixed widths, and a type outside this table is refused by number.
fn pushes(payload: &[u8], at: usize) -> Result<(), Refusal> {
    let mut i = 0usize;
    while i < payload.len() {
        let kind = payload[i];
        i += 1;
        let width = match kind {
            0x00 => match payload[i..].iter().position(|byte| *byte == 0) {
                Some(end) => {
                    i += end + 1;
                    continue;
                }
                None => {
                    return Err(Refusal::new(
                        "action-push-refused",
                        format!("push at byte {at} has an unterminated string value"),
                    ));
                }
            },
            0x01 => 4,        // a float, as four little-endian bytes
            0x02 | 0x03 => 0, // null and undefined
            0x04 => 1,        // a register index
            0x05 => 1,        // a boolean
            0x06 => 4,        // a float, as four little-endian bytes
            0x07 => 4,        // an integer
            0x08 => 1,        // a constant-pool index
            0x09 => 2,        // a 16-bit integer
            other => {
                return Err(Refusal::new(
                    "action-push-refused",
                    format!("push type {other:#04x} at byte {at} is not a value this reader holds"),
                ));
            }
        };
        if i + width > payload.len() {
            return Err(Refusal::new(
                "action-push-truncated",
                format!(
                    "push value at byte {at} declares {width} bytes inside a short payload"
                ),
            ));
        }
        i += width;
    }
    Ok(())
}

/// Bytes as hex, bounded: a refusal names the record's first bytes so the
/// next decision about an unknown opcode is measured rather than guessed.
fn hex(bytes: &[u8]) -> String {
    let mut text = String::new();
    for byte in bytes {
        if !text.is_empty() {
            text.push(' ');
        }
        text.push_str(&format!("{byte:02x}"));
    }
    text
}

/// The canonical text a package carries: one line per instruction, with its
/// opcode, name and payload as hex. A person can diff this; a program can read
/// it.
pub fn canonical(instructions: &[Instruction]) -> String {
    let mut text = String::new();
    for instruction in instructions {
        let mut hex = String::new();
        for byte in &instruction.payload {
            hex.push_str(&format!("{byte:02x}"));
        }
        text.push_str(&format!(
            "op\t{:02x}\t{}\t{}\t{}\n",
            instruction.code,
            instruction.name,
            instruction.payload.len(),
            hex
        ));
    }
    text
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_define_function_record_is_decoded_with_its_length() {
        // name "f\0", then six bytes of definition body, then end.
        let record = [
            0x9b, 0x08, 0x00, b'f', 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00,
        ];
        let instructions = lower(12, &record).expect("a decodable record");
        assert_eq!(instructions[0].name, "define-function");
        assert_eq!(instructions[0].payload.len(), 8);
        assert_eq!(instructions[1].name, "end");
    }

    #[test]
    fn a_length_past_the_record_is_refused_by_name() {
        let refusal = lower(12, &[0x9b, 0x40, 0x00, 0x00]).expect_err("a short record");
        assert_eq!(refusal.code, "action-record-truncated");
        assert!(refusal.detail.contains("64 byte(s)"));
    }

    #[test]
    fn a_string_operand_is_decoded_with_its_text() {
        let instructions = lower(12, &[0x1c, b'n', b'a', b'm', b'e', 0x00, 0x00])
            .expect("a decodable record");
        assert_eq!(instructions[0].name, "get-variable");
        assert_eq!(instructions[0].payload, b"name");
    }

    #[test]
    fn an_opcode_outside_the_table_is_refused_by_number() {
        let refusal = lower(12, &[0x77]).expect_err("an unknown action");
        assert_eq!(refusal.code, "action-opcode-refused");
        assert!(refusal.detail.contains("0x77"));
    }

    #[test]
    fn a_do_init_action_record_starts_after_its_character_id() {
        // id 0x1234, then stop, then end: read from byte 0 the id is two opcodes.
        let record = [0x34, 0x12, 0x07, 0x00];
        let instructions = lower(59, &record).expect("a decodable record");
        assert_eq!(instructions.len(), 2);
        assert_eq!(instructions[0].name, "stop");
    }

    #[test]
    fn a_push_payload_is_walked_and_its_values_kept() {
        // push "a" (00 61 00), integer 7 (07 07 00 00 00), then end
        let record = [
            0x96, 0x08, 0x00, 0x00, 0x61, 0x00, 0x07, 0x07, 0x00, 0x00, 0x00, 0x00,
        ];
        let instructions = lower(12, &record).expect("a decodable record");
        assert_eq!(instructions.len(), 2);
        assert_eq!(instructions[0].name, "push");
        assert_eq!(instructions[1].code, 0x00);
    }

    #[test]
    fn an_unterminated_push_string_is_refused() {
        // push type 0 (a string) whose bytes never reach a terminator
        let record = [0x96, 0x02, 0x00, 0x00, 0x41];
        let refusal = lower(12, &record).expect_err("an unterminated string");
        assert_eq!(refusal.code, "action-push-refused");
        assert!(refusal.detail.contains("unterminated"));
    }

    #[test]
    fn the_canonical_form_is_one_line_per_instruction() {
        let instructions = lower(12, &[0x07, 0x00]).expect("stop then end");
        assert_eq!(canonical(&instructions).lines().count(), 2);
    }
}
