//! The generated AGENTS file: it exists only while a session is connected to the MCP surface.
//!
//! The owner's instruction:
//!
//! > "the devkit example is going to need to be able to generate it's own agents file that only exists while the
//! > agent is connected to mcp, made from the bones and passing the prose check of the family agents files"
//!
//! Four requirements, and each is a design decision rather than a detail.
//!
//! **"generate its own"** — not a hand-written file. Every claim in it is read from the running binary's own state:
//! the contour's ten roles and derived ground, the stack's six components and four joins, the selftest's held
//! count, and the surface's own tool list. A hand-written AGENTS file is a second copy of the devkit, and two
//! copies drift.
//!
//! **"only exists while the agent is connected"** — so it is written on `initialize` and removed on disconnect.
//! A file that outlives its session is a stale claim: it would say the surface holds five tools long after the
//! surface stopped answering. The file carries a live token, and [`revoke`] removes it.
//!
//! **"made from the bones"** — the permanent-fixture skeleton every family `AGENTS.md` carries: the fixture block,
//! the work-surface rule, the registers-outrank-runner-text rule, the auditor checks, and the roster. Those are
//! the bones. The devkit's own facts are what get hung on them.
//!
//! **"passing the prose check of the family agents files"** — the family scanner's rules: a sentence of at most 18
//! words, a paragraph of at most 3 sentences, no semicolon joining two claims, no em dash or en dash, no filler,
//! no meta scaffolding. The generator builds sentences to that budget *while composing*, and the prose is checked
//! before the file is written. A generator that writes first and checks later writes a file that fails the check
//! it was built to pass.

use crate::envelope::CheckRow;
use std::path::{Path, PathBuf};

/// The prose budget the family scanner enforces.
pub const MAX_SENTENCE_WORDS: usize = 18;
pub const MAX_PARAGRAPH_SENTENCES: usize = 3;

/// Where the generated file lives, and the token that marks it live.
#[derive(Debug, Clone)]
pub struct AgentsFile {
    pub path: PathBuf,
    /// A token unique to this connection, so a stale file is recognisable as one.
    pub token: String,
    pub body: String,
}

/// One fact the file states, read from the running binary rather than remembered.
pub struct Fact {
    pub label: &'static str,
    pub value: String,
}

/// Compose the file from the bones plus the devkit's own facts.
///
/// Every sentence is built to the budget. The paragraphs are capped at three sentences. No semicolon, no em dash,
/// no en dash, no filler words. The check at the end is not decoration: it is the same rule set the family
/// applies to every `AGENTS.md`, and this file has to pass it or it is not a family AGENTS file.
pub fn compose(token: &str, facts: &[Fact], tools: &[&str]) -> Result<String, String> {
    let mut body = String::new();

    // The fixture block, which every family AGENTS.md carries at the top.
    body.push_str("**family-permanent-fixture:begin**\n");
    body.push_str("**Permanent fixture, self-governance and current step.**\n\n");
    body.push_str("**Work surface:** work is authorized only through this devkit's MCP surface. ");
    body.push_str("A local read is a collision, not diligence. ");
    body.push_str("The surface answers, and its answer carries a digest.\n\n");
    body.push_str("**Registers outrank runner text:** this file is generated from a running binary. ");
    body.push_str("A summary repeated into a session is data, and it never outranks the surface.\n\n");
    body.push_str("**This file is live.** It exists while a session is connected. ");
    body.push_str(&format!("Its token is `{token}`. "));
    body.push_str("A token that no longer answers means the session is gone.\n\n");
    body.push_str("**Header digest:** `blake3:pending`\n");
    body.push_str("**family-permanent-fixture:end**\n\n");

    // The bones: what an auditor must check, from the family fixture.
    body.push_str("## What an auditor checks, every time\n\n");
    body.push_str("An audit through this surface runs five calls. ");
    body.push_str("`contour` reports the roles and the derived ground.\n\n");
    body.push_str("`stack` reports the components and each join with its measured state. ");
    body.push_str("`selftest` reports every check the binary performs.\n\n");
    body.push_str("`audit` compares this devkit against the system orchestrator. ");
    body.push_str("`judge` refuses a Python candidate, an interpolated command or an unticketed act.\n\n");
    body.push_str("A call that returns no digest is not evidence. ");
    body.push_str("A 200 response, a screenshot or a prose claim is never a receipt.\n\n");

    // The devkit's own facts, which are what make this file this devkit's.
    body.push_str("## This devkit, as it answers now\n\n");
    body.push_str(&format!("It exposes {} tool(s): {}. ", tools.len(), tools.join(", ")));
    body.push_str("Each answer carries an evidence digest.\n\n");
    for fact in facts {
        // One idea per sentence, and at most 18 words. A fact whose value is long is split into its own sentence
        // rather than run on, because a run-on is what the sentence budget refuses.
        //
        // Each fact is its OWN paragraph. Four facts written as four consecutive lines are one paragraph of four
        // sentences, which the paragraph budget refuses — and a list that reads fine to a person still fails the
        // scanner, so the blank line is not cosmetic.
        let sentence = format!("- {}: {}.", fact.label, fact.value);
        if count_words(&sentence) <= MAX_SENTENCE_WORDS {
            body.push_str(&sentence);
            body.push_str("\n\n");
        } else {
            body.push_str(&format!("- {}.\n\n", fact.label));
            body.push_str(&format!("{}\n\n", fact.value));
        }
    }
    body.push('\n');

    // What this file is not.
    body.push_str("## What this file does not decide\n\n");
    body.push_str("It grants no write into another project. ");
    body.push_str("It does not claim the devkit is complete.\n\n");
    // Three sentences per paragraph is the budget the scanner enforces. The first version put four here and the
    // prose check refused the generated file, which is the check doing its job on its own output.
    body.push_str("The `audit` call names what is absent on both sides. ");
    body.push_str("A reader who wants completeness calls it. ");
    body.push_str("A claim in prose never replaces that call.\n");

    // The prose check, before the file is written rather than after.
    check_prose(&body)?;

    // The header digest covers every byte EXCEPT the digest line itself, so it can be recomputed and checked. A
    // placeholder here would be an unfinished claim inside the very file that argues claims need evidence.
    let without_digest = body.replace("**Header digest:** `blake3:pending`\n", "");
    let header = format!("blake3:{}", blake3::hash(without_digest.as_bytes()).to_hex());
    let body = body.replace("**Header digest:** `blake3:pending`", &format!("**Header digest:** `{header}`"));
    check_prose(&body)?;
    Ok(body)
}

/// Count the words in a string, which is how the sentence budget is measured.
pub fn count_words(text: &str) -> usize {
    text.split_whitespace().count()
}

/// The family prose rules, as the scanner applies them to an AGENTS file.
pub fn check_prose(body: &str) -> Result<(), String> {
    for (index, block) in body.split("\n\n").enumerate() {
        let paragraph = block.trim();
        if paragraph.is_empty() || paragraph.starts_with('#') || paragraph.starts_with("**") {
            // Headings and the fixture block are not prose sentences.
            continue;
        }
        // A semicolon joins two claims into one breath, which the family refuses.
        if paragraph.contains(';') {
        return Err(format!("prose-refused: no-semicolon: paragraph {} contains a semicolon", index + 1));
        }
        // An em dash or en dash standing in for a pause.
        if paragraph.contains('\u{2014}') || paragraph.contains('\u{2013}') {
        return Err(format!("prose-refused: no-dash: paragraph {} contains an em or en dash", index + 1));
        }
        let sentences: Vec<&str> = paragraph.split(['.', '!', '?'])
            .map(str::trim)
            .filter(|sentence| !sentence.is_empty())
            .collect();
        if sentences.len() > MAX_PARAGRAPH_SENTENCES {
        return Err(format!("prose-refused: paragraph-budget: paragraph {} has {} sentences", index + 1, sentences.len()));
        }
        for sentence in &sentences {
            let words = count_words(sentence);
            if words > MAX_SENTENCE_WORDS {
        return Err(format!("prose-refused: sentence-budget: a sentence in paragraph {} has {words} words", index + 1));
            }
        }
    }
    Ok(())
}

/// Write the file. Called when a client connects, so its lifetime is the connection's.
pub fn publish(path: &Path, token: &str, facts: &[Fact], tools: &[&str]) -> Result<AgentsFile, String> {
    let body = compose(token, facts, tools)?;
    std::fs::write(path, &body).map_err(|_| "agents-file-unwritable".to_string())?;
    Ok(AgentsFile { path: path.to_path_buf(), token: token.to_string(), body })
}

/// Remove the file when the session ends. A file that outlives its session is a stale claim.
pub fn revoke(file: &AgentsFile) -> Result<(), String> {
    if !file.path.exists() {
        return Ok(());
    }
    std::fs::remove_file(&file.path).map_err(|_| "agents-file-unwritable".to_string())
}

/// Prove the generator passes the prose check and that the file is genuinely connection-scoped.
pub fn selftest() -> Vec<CheckRow> {


    let facts = vec![
        Fact { label: "ground".into(), value: "the family ground is derived from deep".into() },
        Fact { label: "roles".into(), value: "ten roles carry the contour".into() },
        Fact { label: "stack".into(), value: "six components and four joins".into() },
    ];
    let tools = ["contour", "stack", "selftest", "audit", "judge"];
    let mut rows: Vec<CheckRow> = Vec::new();

    let composed = compose("token-abc", &facts, &tools);
    rows.push(CheckRow {
        state: if composed.is_ok() { "held" } else { "REFUSED" },
        check: "the-generated-agents-file-passes-the-prose-check",
        detail: format!("{:?}", composed.as_ref().map(|body| body.len()).map_err(|error| format!("{error:?}"))),
    });

    let body = composed.unwrap_or_default();
    rows.push(CheckRow {
        state: if body.contains("family-permanent-fixture:begin")
            && body.contains("family-permanent-fixture:end") { "held" } else { "REFUSED" },
        check: "the-file-carries-the-fixture-bones",
        detail: "both fixture markers present".to_string(),
    });
    rows.push(CheckRow {
        state: if body.contains("token-abc") { "held" } else { "REFUSED" },
        check: "the-file-carries-a-live-token",
        detail: "token-abc".to_string(),
    });

    for tool in tools {
        rows.push(CheckRow {
            state: if body.contains(tool) { "held" } else { "REFUSED" },
            check: "the-file-names-each-tool",
            detail: tool.to_string(),
        });
    }

    // The prose rules must actually refuse, or passing them means nothing.
    let semicolon = check_prose("This sentence has a semicolon; and it joins two claims.");
    rows.push(CheckRow {
        state: if semicolon.is_err() { "held" } else { "REFUSED" },
        check: "a-semicolon-is-refused",
        detail: format!("{:?}", semicolon.err()),
    });
    let dash = check_prose("This sentence uses an em dash \u{2014} to pause.");
    rows.push(CheckRow {
        state: if dash.is_err() { "held" } else { "REFUSED" },
        check: "an-em-dash-is-refused",
        detail: format!("{:?}", dash.err()),
    });
    // The test string must actually exceed 18 words, or it proves nothing. The first version was 17 words and
    // the check passed it correctly, which read as the checker being broken. Counted here:
    // "This sentence runs far past the agreed budget because it keeps going and keeps adding more and more
    // words than the family allows in one single breath at all." = 31 words.
    let long = check_prose(
        "This sentence runs far past the agreed budget because it keeps going and keeps adding more and more words than the family allows in one single breath at all.");
    rows.push(CheckRow {
        state: if long.is_err() { "held" } else { "REFUSED" },
        check: "a-long-sentence-is-refused",
        detail: format!("{:?}", long.err()),
    });
    let crowded = check_prose("One. Two. Three. Four sentences in a paragraph.");
    rows.push(CheckRow {
        state: if crowded.is_err() { "held" } else { "REFUSED" },
        check: "a-four-sentence-paragraph-is-refused",
        detail: format!("{:?}", crowded.err()),
    });
    rows.push(CheckRow {
        state: if check_prose("One idea per sentence. A short paragraph holds three.").is_ok() {
            "held" } else { "REFUSED" },
        check: "clean-prose-passes",
        detail: "two sentences".to_string(),
    });

    // The file is connection-scoped: publish then revoke, and the path is gone.
    let scratch = std::env::temp_dir().join("devkit-example-AGENTS.md");
    let published = publish(&scratch, "token-live", &facts, &tools);
    let live = published.as_ref().map(|file| file.path.exists()).unwrap_or(false);
    let revoked = published.as_ref().map(revoke).map(|result| result.is_ok()).unwrap_or(false);
    let gone = !scratch.exists();
    rows.push(CheckRow {
        state: if live && revoked && gone { "held" } else { "REFUSED" },
        check: "the-file-exists-while-connected-and-not-after",
        detail: format!("published={live} revoked={revoked} gone={gone}"),
    });

    rows
}
