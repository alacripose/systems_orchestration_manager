//! The example's modules, adapted to this framework's type surface.
//!
//! The example reports a selftest as `Vec<(bool, &'static str, String)>`. That tuple is exactly the shape this
//! framework exists to refuse: a bool that can be ignored, a name that can be a string literal with a typo, and
//! no refusal that a caller must match. So merged modules return `Vec<Row>` and a failing row carries a
//! `Refusal`.

use crate::result::Refusal;

/// One selftest row. A row that did not hold carries the refusal that explains it.
#[derive(Debug, Clone)]
pub struct Row {
    pub held: bool,
    pub check: &'static str,
    pub detail: String,
    pub refusal: Option<Refusal>,
}

impl Row {
    pub fn held(check: &'static str, detail: impl Into<String>) -> Self {
        Self { held: true, check, detail: detail.into(), refusal: None }
    }

    /// A row that did NOT hold. The refusal is required, so an unexplained failure cannot be represented.
    pub fn refused(check: &'static str, refusal: Refusal) -> Self {
        let detail = refusal.detail();
        Self { held: false, check, detail, refusal: Some(refusal) }
    }
}

/// Adapt a module's own boolean check into a Row, naming the refusal when it does not hold.
///
/// The argument order is `(ok, check, detail)` — condition first — because that is how the example's modules
/// already build their rows: `rows.push((condition, "name", detail))`. Matching their order means the merge
/// rewrites the call form without rewriting every argument, and a mechanical rewrite that reorders arguments is
/// how a merge silently turns a passing check into a passing check on the wrong value.
pub fn require(ok: bool, check: &'static str, detail: impl Into<String>) -> Row {
    if ok {
        Row::held(check, detail)
    } else {
        Row::refused(check, Refusal::UntypedReturn { call: check.to_string() })
    }
}
