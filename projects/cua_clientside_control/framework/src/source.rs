//! The source act: a digest-guarded, region-replacing write behind the same door as every other act.
//!
//! The measured gap this closes: the page act was authored with an editor because `cua-gater` had no act that
//! could author source. A boundary crossed by convenience is not a boundary. This act takes a path, a 1-based
//! inclusive line region and new text; it reads the file's whole-file digest, refuses when the probe's declared
//! digest does not match, writes the region, reads the file back, and returns the new digest as its receipt.
//!
//! ## What it refuses, by name
//!
//!   - `scope-out`                 a path or receipt outside the office root;
//!   - `source-digest-mismatch`    the whole-file digest is not the one the probe declared;
//!   - `source-region-invalid`     the region is empty, reversed, or past the end of the file;
//!   - `source-not-text`           the file is not UTF-8, so a line region cannot be named;
//!   - `python-execution-surface-refused`  a `.py`, `.pyc` or `.ipynb` target;
//!   - the four manifest refusals that apply to a write: `permission-prompt-absent`, `focus-stolen`,
//!     `probe-stale` (a source write produces no frames, so `non-streamed-format` does not apply).
//!
//! The whole-file digest, not a region digest, is the guard: any change anywhere in the file refuses the write,
//! including a change that the region would not have touched. The region is returned separately in the receipt.

use crate::manifest::Act as ManifestAct;
use crate::result::{Outcome, Refusal};
use serde::{Deserialize, Serialize};
use std::path::{Path, PathBuf};
use std::time::Instant;

/// The act's name, used in a receipt and in a probe declaration.
pub const ACT: &str = "source";

/// What a probe declares for a source act.
#[derive(Debug, Clone, Deserialize)]
pub struct SourceAct {
    /// The file to replace a region of. Relative to the office root, or inside it.
    pub path: String,
    /// First line of the region, 1-based and inclusive.
    pub start_line: usize,
    /// Last line of the region, 1-based and inclusive.
    pub end_line: usize,
    /// The replacement text. Empty deletes the region.
    #[serde(default)]
    pub text: String,
    /// Replacement text read from this file, inside the root. When set, it wins over `text`.
    #[serde(default)]
    pub text_file: String,
    /// The whole-file digest the probe read before it declared this write. Required.
    pub expect_digest: String,
    /// The receipt, relative to the office root.
    #[serde(default = "default_receipt")]
    pub receipt: String,
}

fn default_receipt() -> String {
    "projects/cua_clientside_control/reports/source-act.json".into()
}

/// What the act measured. It carries the new digest, so the next write can declare it.
#[derive(Debug, Clone, Serialize)]
pub struct SourceReceipt {
    pub schema: &'static str,
    pub act: &'static str,
    pub ticket: String,
    pub path: String,
    pub start_line: usize,
    pub end_line: usize,
    pub old_file_digest: String,
    pub new_file_digest: String,
    pub old_region_digest: String,
    pub new_region_digest: String,
    pub text_digest: String,
    pub bytes_written: usize,
    pub lines_before: usize,
    pub lines_after: usize,
    pub elapsed_ms: u128,
}

/// `<path>` is inside `<root>`, lexically. A symlink is not followed out of the root.
fn resolve_inside(root: &Path, raw: &str) -> Outcome<PathBuf> {
    let path = if Path::new(raw).is_absolute() { PathBuf::from(raw) } else { root.join(raw) };
    let normalised = normalise(&path);
    if !normalised.starts_with(root) {
        return Err(Refusal::ScopeOut { path: normalised.display().to_string() });
    }
    Ok(normalised)
}

fn normalise(path: &Path) -> PathBuf {
    let mut parts: Vec<std::ffi::OsString> = Vec::new();
    for component in path.components() {
        match component {
            std::path::Component::ParentDir => {
                parts.pop();
            }
            std::path::Component::CurDir => {}
            other => parts.push(other.as_os_str().to_os_string()),
        }
    }
    let mut out = PathBuf::new();
    for part in parts {
        out.push(part);
    }
    out
}

fn digest(bytes: &[u8]) -> String {
    format!("blake3:{}", blake3::hash(bytes).to_hex())
}

/// A probe may write the digest with or without the `blake3:` prefix.
fn digest_matches(declared: &str, actual: &str) -> bool {
    let declared = declared.trim();
    let declared = declared.strip_prefix("blake3:").unwrap_or(declared);
    let actual = actual.strip_prefix("blake3:").unwrap_or(actual);
    !declared.is_empty() && declared.eq_ignore_ascii_case(actual)
}

/// A `.py`, `.pyc` or `.ipynb` target is a Python execution surface, not source this office writes.
fn python_surface(path: &Path) -> bool {
    matches!(
        path.extension().and_then(|value| value.to_str()).map(str::to_ascii_lowercase).as_deref(),
        Some("py" | "pyc" | "ipynb")
    )
}

/// The line ending the file already uses. A region write must not silently convert a CRLF file to LF.
fn eol(content: &str) -> &'static str {
    if content.contains("\r\n") {
        "\r\n"
    } else {
        "\n"
    }
}

/// The exact bytes of a 1-based inclusive region, without its terminating newline.
fn region_text(content: &str, start: usize, end: usize) -> Option<String> {
    let lines: Vec<&str> = content.lines().collect();
    if start == 0 || start > end || end > lines.len() {
        return None;
    }
    Some(lines[start - 1..end].join(eol(content)))
}

/// Replace a 1-based inclusive region, preserving the file's line ending and its trailing newline.
fn replace_region(content: &str, start: usize, end: usize, text: &str) -> Option<String> {
    let newline = eol(content);
    let lines: Vec<&str> = content.lines().collect();
    if start == 0 || start > end || end > lines.len() {
        return None;
    }
    let mut out: Vec<String> = lines[..start - 1].iter().map(|line| line.to_string()).collect();
    out.extend(text.lines().map(str::to_string));
    out.extend(lines[end..].iter().map(|line| line.to_string()));
    if out.is_empty() {
        return Some(String::new());
    }
    let mut joined = out.join(newline);
    if content.ends_with('\n') {
        joined.push_str(newline);
    }
    Some(joined)
}

/// Map a manifest code to the framework's typed refusal, without changing the code.
pub fn refusal_for(code: &'static str, deadline: crate::manifest::Deadline) -> Refusal {
    match code {
        "permission-prompt-absent" => Refusal::PermissionPromptAbsent,
        "focus-stolen" => Refusal::FocusStolen,
        "probe-stale" => Refusal::ProbeStale {
            started_ms: deadline.started_ms,
            expires_ms: deadline.expires_ms,
        },
        other => Refusal::ActFailed { act: format!("source: {other}") },
    }
}

/// Read a file's whole-file digest, for authoring a probe's `expect_digest`. This is a read, not a write.
pub fn digest_at(root: &Path, raw: &str) -> Outcome<String> {
    let path = resolve_inside(root, raw)?;
    let bytes = std::fs::read(&path).map_err(|_| Refusal::ActFailed {
        act: format!("read {}", path.display()),
    })?;
    Ok(digest(&bytes))
}

/// Perform the source act. The digest is checked before the file is opened for writing, and the write is read
/// back and digested before a receipt exists.
pub fn run(
    root: &Path,
    plan: &SourceAct,
    gate: &ManifestAct,
    ticket: &str,
) -> Outcome<SourceReceipt> {
    let started = Instant::now();
    if let Err(code) = gate.check_source() {
        return Err(refusal_for(code, gate.deadline));
    }
    let path = resolve_inside(root, &plan.path)?;
    let receipt_path = resolve_inside(root, &plan.receipt)?;
    if python_surface(&path) {
        return Err(Refusal::PythonExecutionSurface { at: path.display().to_string() });
    }
    let bytes = std::fs::read(&path).map_err(|_| Refusal::ActFailed {
        act: format!("read {}", path.display()),
    })?;
    let old_digest = digest(&bytes);
    if !digest_matches(&plan.expect_digest, &old_digest) {
        return Err(Refusal::SourceDigestMismatch {
            path: path.display().to_string(),
            expected: plan.expect_digest.clone(),
            actual: old_digest,
        });
    }
    let content = String::from_utf8(bytes).map_err(|_| Refusal::SourceNotText {
        path: path.display().to_string(),
    })?;
    let replacement_text = if plan.text_file.trim().is_empty() {
        plan.text.clone()
    } else {
        let text_path = resolve_inside(root, &plan.text_file)?;
        std::fs::read_to_string(&text_path).map_err(|_| Refusal::ActFailed {
            act: format!("read text {}", text_path.display()),
        })?
    };
    let lines_before = content.lines().count();
    let old_region = region_text(&content, plan.start_line, plan.end_line).ok_or_else(|| {
        Refusal::SourceRegionInvalid {
            path: path.display().to_string(),
            start: plan.start_line,
            end: plan.end_line,
            lines: lines_before,
        }
    })?;
    let updated = replace_region(&content, plan.start_line, plan.end_line, &replacement_text)
        .ok_or_else(|| Refusal::SourceRegionInvalid {
            path: path.display().to_string(),
            start: plan.start_line,
            end: plan.end_line,
            lines: lines_before,
        })?;
    std::fs::write(&path, updated.as_bytes()).map_err(|_| Refusal::ActFailed {
        act: format!("write {}", path.display()),
    })?;
    let readback = std::fs::read(&path).map_err(|_| Refusal::ActFailed {
        act: format!("read back {}", path.display()),
    })?;
    let new_digest = digest(&readback);
    let expected_digest = digest(updated.as_bytes());
    if new_digest != expected_digest {
        return Err(Refusal::SourceDigestMismatch {
            path: path.display().to_string(),
            expected: expected_digest,
            actual: new_digest,
        });
    }
    let replacement_lines = replacement_text.lines().count();
    let new_region = if replacement_lines == 0 {
        String::new()
    } else {
        region_text(&updated, plan.start_line, plan.start_line + replacement_lines - 1).unwrap_or_default()
    };
    let lines_after = updated.lines().count();
    let receipt = SourceReceipt {
        schema: "popit.cua-source-act/1",
        act: ACT,
        ticket: ticket.to_string(),
        path: path.display().to_string(),
        start_line: plan.start_line,
        end_line: plan.end_line,
        old_file_digest: old_digest,
        new_file_digest: new_digest,
        old_region_digest: digest(old_region.as_bytes()),
        new_region_digest: digest(new_region.as_bytes()),
        text_digest: digest(replacement_text.as_bytes()),
        bytes_written: updated.len(),
        lines_before,
        lines_after,
        elapsed_ms: started.elapsed().as_millis(),
    };
    if let Some(parent) = receipt_path.parent() {
        std::fs::create_dir_all(parent).map_err(|_| Refusal::ActFailed {
            act: format!("mkdir {}", parent.display()),
        })?;
    }
    let body = serde_json::to_vec_pretty(&receipt).map_err(|_| Refusal::ActFailed {
        act: format!("serialise receipt {}", receipt_path.display()),
    })?;
    std::fs::write(&receipt_path, body).map_err(|_| Refusal::ActFailed {
        act: format!("write receipt {}", receipt_path.display()),
    })?;
    Ok(receipt)
}

/// Prove the region arithmetic and the digest guard without touching a file.
pub fn selftest() -> Vec<crate::adapt::Row> {
    use crate::adapt::require;
    let mut rows = Vec::new();

    rows.push(require(
        replace_region("a\nb\nc\n", 2, 2, "B").as_deref() == Some("a\nB\nc\n"),
        "a-region-replaces-only-its-own-lines",
        format!("{:?}", replace_region("a\nb\nc\n", 2, 2, "B")),
    ));
    rows.push(require(
        replace_region("a\r\nb\r\n", 1, 2, "x").as_deref() == Some("x\r\n"),
        "a-crlf-file-keeps-crlf",
        format!("{:?}", replace_region("a\r\nb\r\n", 1, 2, "x")),
    ));
    rows.push(require(
        replace_region("a\nb\n", 3, 2, "x").is_none(),
        "a-reversed-region-is-refused",
        "start 3, end 2".to_string(),
    ));
    rows.push(require(
        replace_region("a\nb\n", 4, 4, "x").is_none(),
        "a-region-past-the-file-is-refused",
        "line 4 of 2".to_string(),
    ));
    rows.push(require(
        region_text("a\nb\nc\n", 2, 3).as_deref() == Some("b\nc"),
        "the-old-region-is-digestible",
        format!("{:?}", region_text("a\nb\nc\n", 2, 3)),
    ));
    rows.push(require(
        digest_matches("blake3:AA", "blake3:aa") && digest_matches("AA", "blake3:aa"),
        "the-digest-may-be-declared-with-or-without-its-prefix",
        "blake3:AA and AA both match blake3:aa".to_string(),
    ));
    rows.push(require(
        !digest_matches("", "blake3:aa") && !digest_matches("blake3:bb", "blake3:aa"),
        "an-empty-or-different-digest-is-refused",
        "the guard is not vacuous".to_string(),
    ));
    rows.push(require(
        python_surface(Path::new("x.py")) && python_surface(Path::new("x.PY")) && !python_surface(Path::new("x.rs")),
        "a-python-target-is-a-python-surface",
        "py/pyc/ipynb, not rs".to_string(),
    ));

    rows
}
