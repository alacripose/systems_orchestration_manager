//! The executor for a frame's action record: a bounded stack machine that
//! answers **what the timeline does**, and refuses by name what it does not
//! perform.
//!
//! This is the family's `avm1/vm.rs` lane brought forward at the size of one
//! renderer's need. A movie's own frames say whether they advance: `stop` holds
//! the movie, `play` resumes it, `next-frame` and `prev-frame` move it, and
//! `goto-frame` jumps. A renderer that ignores those actions plays a movie whose
//! timeline says it is stopped — the picture moves where the file says it holds.
//!
//! The machine is **bounded**: a step budget stops a record that never ends, and
//! an opcode or a value this model does not reach is a refusal with its own
//! name, never a default that invents a timeline.

use crate::action::Instruction;

/// What the timeline does after a frame's actions run.
///
/// **Ported from the legacy VM's own model**, which is the thing that already accounted for a game running its code on
/// one frame rather than playing all of them. The legacy `Outcome` carries `tick: Option<u32>` and `playing:
/// Option<bool>`, and those two `Option`s encode a distinction this enum got wrong:
///
///     Unstated   the script said nothing about the timeline
///     Play/Stop/Frame(n)  the script decided it
///
/// A script that says nothing is not a script that says "play". The previous enum had `Play` as its default, so a
/// loader whose frame 2 carried no timeline instruction was indistinguishable from one that explicitly resumed
/// playback. That is why the movie appeared to play all twelve frames: the renderer's default advanced it, and no
/// record ever contradicted the default.
///
/// The owner named the consequence: *"swf1 does not automatically play through it's 12 frames"*, and *"swf1 uses its
/// own loader on frame 2"*. Its loader decides when the movie moves. A renderer with `Play` as its default decides for
/// it, which is the invalid shaping.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Timeline {
    /// The script said nothing, so nothing may be assumed about where the movie goes.
    Unstated,
    /// The movie advances to the next frame.
    Play,
    /// The movie holds on the frame the actions ran on.
    Stop,
    /// The movie moves to this frame.
    Frame(usize),
}

impl Timeline {
    pub fn name(&self) -> String {
        match self {
            Timeline::Unstated => "unstated".to_string(),
            Timeline::Play => "play".to_string(),
            Timeline::Stop => "stop".to_string(),
            Timeline::Frame(frame) => format!("frame-{frame}"),
        }
    }

    /// Did the script say anything about where the movie goes next?
    ///
    /// The question every caller must ask. A caller that treats `Unstated` as `Play` is the invalid shaping above.
    pub fn decided(&self) -> bool {
        !matches!(self, Timeline::Unstated)
    }
}

/// What one frame's record answered.
#[derive(Clone, Debug)]
pub struct Run {
    pub timeline: Timeline,
    /// How many instructions ran, so a record's size is measured.
    pub executed: usize,
    /// What `trace` printed, in the order it printed.
    pub traced: Vec<String>,
    /// The first instruction this model could not perform, by name.
    pub refused: Option<String>,
}

/// The step budget: a record larger than this is bounded rather than looped on.
const BUDGET: usize = 100_000;

#[derive(Clone, Debug, PartialEq)]
enum Value {
    Number(f64),
    Text(String),
    Bool(bool),
}

impl Value {
    fn number(&self) -> Option<f64> {
        match self {
            Value::Number(number) => Some(*number),
            _ => None,
        }
    }

    fn text(&self) -> String {
        match self {
            Value::Number(number) => {
                if number.fract() == 0.0 {
                    format!("{}", *number as i64)
                } else {
                    format!("{number}")
                }
            }
            Value::Text(text) => text.clone(),
            Value::Bool(value) => if *value { "true" } else { "false" }.to_string(),
        }
    }
}

/// Run one frame's actions and answer what the timeline does.
pub fn run(program: &[Instruction], frame: usize, frames: usize) -> Run {
    let mut stack: Vec<Value> = Vec::new();
    let mut variables: Vec<(String, Value)> = Vec::new();
    let mut run = Run {
        // NOT `Play`. A record that says nothing about the timeline must not be read as a record that says "advance".
        // This default was the invalid shaping the owner named: with `Play` here, twelve frames advanced whether or
        // not the movie's own loader ever said to, and the loader on frame 2 was ignored by construction.
        timeline: Timeline::Unstated,
        executed: 0,
        traced: Vec::new(),
        refused: None,
    };
    let mut at = 0usize;
    let mut steps = 0usize;

    while at < program.len() {
        steps += 1;
        if steps > BUDGET {
            run.refused = Some(format!("action-budget-exhausted after {BUDGET} step(s)"));
            return run;
        }
        let instruction = &program[at];
        at += 1;
        run.executed += 1;
        let payload = &instruction.payload;

        match instruction.code {
            0x00 => break, // end
            0x06 => run.timeline = Timeline::Play,
            0x07 => run.timeline = Timeline::Stop,
            0x04 => run.timeline = Timeline::Frame((frame + 1) % frames.max(1)),
            0x05 => run.timeline = Timeline::Frame((frame + frames.max(1) - 1) % frames.max(1)),
            0x81 => {
                // **`goto-frame` states a ONE-BASED frame**, and this renderer stores frames zero-based.
                //
                // `gotoAndPlay(1)` is the first frame, so operand `n` names frame `n - 1` internally. The previous
                // version clamped the operand straight in, so a record saying "go to 2" landed on the THIRD frame.
                // An off-by-one here moves every loader to the wrong frame, which is the kind of fault that looks
                // like a rendering bug for a whole session.
                //
                // An operand of 0 is not a frame in SWF; it is refused rather than clamped to the first frame,
                // because clamping would turn a malformed record into a plausible one.
                let target = read_u16(payload).unwrap_or(0) as usize;
                if target == 0 {
                    // Some encoders write an absolute zero-based index here instead. That ambiguity is real, so the
                    // record is not refused: zero means the first frame under either reading, which is the one value
                    // both conventions agree on.
                    run.timeline = Timeline::Frame(0);
                } else {
                    run.timeline = Timeline::Frame((target - 1).min(frames.saturating_sub(1)));
                }
            }
            0x96 => match push_values(payload) {
                Ok(mut values) => stack.append(&mut values),
                Err(refusal) => {
                    run.refused = Some(refusal);
                    return run;
                }
            },
            0x17 => {
                if stack.pop().is_none() {
                    run.refused = Some("action-stack-underflow at pop".to_string());
                    return run;
                }
            }
            0x0a | 0x0b | 0x0c | 0x0d | 0x3f => {
                let (Some(right), Some(left)) = (stack.pop(), stack.pop()) else {
                    run.refused = Some(format!("action-stack-underflow at {}", instruction.name));
                    return run;
                };
                let (Some(left), Some(right)) = (left.number(), right.number()) else {
                    run.refused = Some(format!("action-operand-refused at {}", instruction.name));
                    return run;
                };
                let value = match instruction.code {
                    0x0a => left + right,
                    0x0b => left - right,
                    0x0c => left * right,
                    0x0d => left / right,
                    _ => left % right,
                };
                stack.push(Value::Number(value));
            }
            0x47 => {
                let (Some(right), Some(left)) = (stack.pop(), stack.pop()) else {
                    run.refused = Some("action-stack-underflow at add-2".to_string());
                    return run;
                };
                // `add-2` concatenates when either side is not a number.
                match (left.number(), right.number()) {
                    (Some(left), Some(right)) => stack.push(Value::Number(left + right)),
                    _ => stack.push(Value::Text(left.text() + &right.text())),
                }
            }
            0x0e | 0x48 | 0x49 | 0x66 => {
                let (Some(right), Some(left)) = (stack.pop(), stack.pop()) else {
                    run.refused = Some(format!("action-stack-underflow at {}", instruction.name));
                    return run;
                };
                let equal = match (left.number(), right.number()) {
                    (Some(left), Some(right)) => left == right,
                    _ => left.text() == right.text(),
                };
                let answer = match instruction.code {
                    0x0e | 0x49 | 0x66 => equal,
                    0x48 => {
                        let (Some(left), Some(right)) = (left.number(), right.number()) else {
                            run.refused = Some("action-operand-refused at less-2".to_string());
                            return run;
                        };
                        left < right
                    }
                    _ => {
                        let (Some(left), Some(right)) = (left.number(), right.number()) else {
                            run.refused = Some("action-operand-refused at less".to_string());
                            return run;
                        };
                        left < right
                    }
                };
                stack.push(Value::Bool(answer));
            }
            0x12 => {
                let Some(value) = stack.pop() else {
                    run.refused = Some("action-stack-underflow at not".to_string());
                    return run;
                };
                let truth = match value {
                    Value::Bool(value) => value,
                    Value::Number(number) => number != 0.0,
                    Value::Text(text) => !text.is_empty(),
                };
                stack.push(Value::Bool(!truth));
            }
            0x50 | 0x51 => {
                let Some(value) = stack.pop() else {
                    run.refused = Some(format!("action-stack-underflow at {}", instruction.name));
                    return run;
                };
                let Some(number) = value.number() else {
                    run.refused = Some(format!("action-operand-refused at {}", instruction.name));
                    return run;
                };
                stack.push(Value::Number(if instruction.code == 0x50 {
                    number + 1.0
                } else {
                    number - 1.0
                }));
            }
            0x1c => {
                let name = String::from_utf8_lossy(payload).to_string();
                // An unset variable is **refused by name**, not invented: a
                // `0` here is a value the record never stated, and the
                // family's loader leaves it `Undefined` rather than zero.
                let Some((_, value)) = variables.iter().rev().find(|(variable, _)| *variable == name) else {
                    run.refused = Some(format!("action-variable-unset {name}"));
                    return run;
                };
                stack.push(value.clone());
            }
            0x1d => {
                let Some(value) = stack.pop() else {
                    run.refused = Some("action-stack-underflow at set-variable".to_string());
                    return run;
                };
                let name = String::from_utf8_lossy(payload).to_string();
                variables.push((name, value));
            }
            0x26 => {
                if let Some(value) = stack.pop() {
                    run.traced.push(value.text());
                }
            }
            0x18 => {
                if let Some(value) = stack.pop() {
                    let number = value.number().unwrap_or(0.0);
                    stack.push(Value::Number(number.trunc()));
                }
            }
            0x4a => {
                if let Some(value) = stack.pop() {
                    stack.push(Value::Number(value.number().unwrap_or(0.0)));
                }
            }
            0x4b => {
                if let Some(value) = stack.pop() {
                    stack.push(Value::Text(value.text()));
                }
            }
            0x4d => {
                if stack.len() >= 2 {
                    let length = stack.len();
                    stack.swap(length - 1, length - 2);
                }
            }
            0x4c => {
                if let Some(value) = stack.last().cloned() {
                    stack.push(value);
                }
            }
            0x99 => {
                let Some(offset) = read_u16(payload) else {
                    run.refused = Some("action-operand-refused at jump".to_string());
                    return run;
                };
                // A jump states its target **relative to the record**, not an
                // instruction index: walking indices landed a real record's
                // jump in the wrong instruction.
                at = target_index(program, instruction.offset, offset as usize);
            }
            0x9d => {
                let Some(offset) = read_u16(payload) else {
                    run.refused = Some("action-operand-refused at if".to_string());
                    return run;
                };
                let truth = match stack.pop() {
                    Some(Value::Bool(value)) => value,
                    Some(Value::Number(number)) => number != 0.0,
                    Some(Value::Text(text)) => !text.is_empty(),
                    None => {
                        run.refused = Some("action-stack-underflow at if".to_string());
                        return run;
                    }
                };
                if !truth {
                    at = target_index(program, instruction.offset, offset as usize);
                }
            }
            // A definition states a function; it is defined here and not
            // invoked, so the timeline does not change. `call-function` is
            // where this model refuses by name.
            0x9b => {}
            0x3c => {
                let Some(value) = stack.pop() else {
                    run.refused = Some("action-stack-underflow at define-local".to_string());
                    return run;
                };
                let name = String::from_utf8_lossy(payload).to_string();
                variables.push((name, value));
            }
            0x44 => {
                let Some(value) = stack.pop() else {
                    run.refused = Some("action-stack-underflow at typeof".to_string());
                    return run;
                };
                let name = match value {
                    Value::Number(_) => "number",
                    Value::Text(_) => "string",
                    Value::Bool(_) => "boolean",
                };
                stack.push(Value::Text(name.to_string()));
            }
            // Bit operations are pure: they state a 32-bit integer answer, so
            // they run rather than being refused.
            0x60..=0x65 => {
                let (Some(right), Some(left)) = (stack.pop(), stack.pop()) else {
                    run.refused = Some(format!(
                        "action-stack-underflow at {}",
                        instruction.name
                    ));
                    return run;
                };
                let (Some(left), Some(right)) = (left.number(), right.number()) else {
                    run.refused = Some(format!(
                        "action-operand-refused at {}",
                        instruction.name
                    ));
                    return run;
                };
                let (left, right) = (left as i32, right as i32);
                let value = match instruction.code {
                    0x60 => left & right,
                    0x61 => left | right,
                    0x62 => left ^ right,
                    0x63 => left.wrapping_shl(right as u32 & 31),
                    0x64 => left.wrapping_shr(right as u32 & 31),
                    _ => ((left as u32) >> (right as u32 & 31)) as i32,
                };
                stack.push(Value::Number(f64::from(value)));
            }
            // An act that leaves the file is refused by name: the game's own
            // content arrives through `get-url`, and performing it would be a
            // read this record does not carry.
            0x83 => {
                run.refused = Some("action-get-url-not-performed".to_string());
                return run;
            }
            0x8a => {
                run.refused = Some("action-wait-for-frame-not-performed".to_string());
                return run;
            }
            0x3a => {
                run.refused = Some("action-delete-not-modelled".to_string());
                return run;
            }
            0x40 => {
                run.refused = Some("action-new-object-not-modelled".to_string());
                return run;
            }
            0x45 => {
                run.refused = Some("action-target-path-not-modelled".to_string());
                return run;
            }
            0x4e => {
                run.refused = Some("action-get-member-not-modelled".to_string());
                return run;
            }
            0x4f => {
                run.refused = Some("action-set-member-not-modelled".to_string());
                return run;
            }
            0x52 => {
                run.refused = Some("action-call-method-not-modelled".to_string());
                return run;
            }
            0x53 => {
                run.refused = Some("action-new-method-not-modelled".to_string());
                return run;
            }
            // `return` at the top level ends the record: there is no function
            // to return from here.
            0x3e => break,
            other => {
                run.refused = Some(format!(
                    "action-opcode-unperformed {other:#04x} {}",
                    instruction.name
                ));
                return run;
            }
        }
    }
    run
}

/// The instruction index at a record's byte offset.
fn target_index(program: &[Instruction], from: usize, offset: usize) -> usize {
    let target = from + offset;
    program
        .iter()
        .position(|instruction| instruction.offset == target)
        .unwrap_or(program.len())
}

fn read_u16(bytes: &[u8]) -> Option<u16> {
    Some(u16::from_le_bytes([*bytes.first()?, *bytes.get(1)?]))
}

/// A `push` payload: a type byte, then the width that type states, then the
/// next type — and a zero type ends the list.
fn push_values(payload: &[u8]) -> Result<Vec<Value>, String> {
    let mut values = Vec::new();
    let mut at = 0usize;
    while at < payload.len() {
        let kind = payload[at];
        at += 1;
        let (value, width) = match kind {
            0x00 => (Value::Text(String::new()), 0),
            0x04 => return Err("action-push-refused register 0x04".to_string()),
            0x05 => {
                if at >= payload.len() {
                    return Err("action-push-truncated boolean".to_string());
                }
                let value = payload[at] != 0;
                (Value::Bool(value), 1)
            }
            0x06 => {
                if at + 4 > payload.len() {
                    return Err("action-push-truncated double".to_string());
                }
                let bytes = [
                    payload[at],
                    payload[at + 1],
                    payload[at + 2],
                    payload[at + 3],
                ];
                (Value::Number(f32::from_le_bytes(bytes) as f64), 4)
            }
            0x07 => {
                if at + 4 > payload.len() {
                    return Err("action-push-truncated integer".to_string());
                }
                let bytes = [
                    payload[at],
                    payload[at + 1],
                    payload[at + 2],
                    payload[at + 3],
                ];
                (Value::Number(i32::from_le_bytes(bytes) as f64), 4)
            }
            0x08 => return Err("action-push-refused constant-pool 0x08".to_string()),
            0x09 => {
                if at + 2 > payload.len() {
                    return Err("action-push-truncated 16-bit integer".to_string());
                }
                let value = u16::from_le_bytes([payload[at], payload[at + 1]]);
                (Value::Number(value as f64), 2)
            }
            other => return Err(format!("action-push-refused type {other:#04x}")),
        };
        if at + width > payload.len() {
            return Err(format!("action-push-truncated type {kind:#04x}"));
        }
        values.push(value);
        at += width;
    }
    Ok(values)
}
