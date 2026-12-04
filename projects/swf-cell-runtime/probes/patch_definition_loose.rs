//! Patch probe: decode a `define-function` that states no body length.
//!
//! swf2 paints a blank frame and holds after frame 0 because its init record refuses at instruction 1
//! on a 7-byte `define-function`; the rest of init never runs, so the movie has no picture to show.
//! Ruffle reads that record. The shapes are named here and tried in turn rather than special-casing a
//! file: the strict shape with a length, the other arm's shape, and the shape with no length at all.

use std::fs;

fn main() {
    let root = std::env::args().nth(1).unwrap_or_else(|| ".".to_string());
    let path = format!("{root}/src/script.rs");
    let mut text = fs::read_to_string(&path).expect("script.rs unreadable");
    if text.contains("fn definition_loose(") {
        println!("script.rs already carries definition_loose");
        return;
    }
    let marker = "fn definition2(payload: &[u8]) -> Option<(String, Function)> {";
    assert_eq!(text.matches(marker).count(), 1, "definition2 anchor");
    let mut block = String::from(concat!(
        "/// The same definition without a stated body length: the name, the parameter count, each\n",
        "/// parameter, and then every remaining byte is the body. A record that states no length is\n",
        "/// still a definition, and refusing it stopped swf2 at instruction 1 of its init record so\n",
        "/// the rest of init never ran and the movie held on a blank frame.\n",
        "fn definition_loose(payload: &[u8]) -> Option<(String, Function)> {\n",
        "    let end = payload.iter().position(|byte| *byte == 0)?;\n",
        "    let name = String::from_utf8_lossy(&payload[..end]).to_string();\n",
        "    let mut cursor = end + 1;\n",
        "    let count = read_u16(payload.get(cursor..)?)?;\n",
        "    cursor += 2;\n",
        "    let mut params = Vec::new();\n",
        "    for _ in 0..count {\n",
        "        let register = *payload.get(cursor)?;\n",
        "        cursor += 1;\n",
        "        let end = payload[cursor..].iter().position(|byte| *byte == 0)?;\n",
        "        params.push((register, String::from_utf8_lossy(&payload[cursor..cursor + end]).to_string()));\n",
        "        cursor += end + 1;\n",
        "    }\n",
        "    let (body, _) = crate::action::lower_tolerant(12, payload.get(cursor..)?);\n",
        "    Some((name, Function { params, body }))\n",
        "}\n\n",
    ));
    block.push_str(marker);
    text = text.replace(marker, &block);
    for (from, to) in [
        (
            "let Some((name, function)) = definition(payload) else {",
            "let Some((name, function)) = definition(payload).or_else(|| definition2(payload)).or_else(|| definition_loose(payload)) else {",
        ),
        (
            "let Some((name, function)) = definition2(payload) else {",
            "let Some((name, function)) = definition2(payload).or_else(|| definition(payload)).or_else(|| definition_loose(payload)) else {",
        ),
    ] {
        assert_eq!(text.matches(from).count(), 1, "arm anchor");
        text = text.replace(from, to);
    }
    fs::write(&path, &text).expect("script.rs unwritable");
    println!(
        "script.rs {} bytes: definition_loose added, both arms try every shape",
        text.len()
    );
}
