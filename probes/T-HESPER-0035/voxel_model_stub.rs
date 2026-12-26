//! Minimal stand-in for the voxel_model refusal vocabulary used by budget.rs.
//! Only the names budget.rs reads are present: RefusalKind::OutOfDeclaredRange,
//! Refusal::new, Refusal::owned, kind(), detail() and Refused<T>.
use std::borrow::Cow;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum RefusalKind {
    OutOfDeclaredRange,
}

impl RefusalKind {
    pub const fn name(&self) -> &'static str {
        match self {
            RefusalKind::OutOfDeclaredRange => "out_of_declared_range",
        }
    }
}

#[derive(Clone, Debug)]
pub struct Refusal {
    kind: RefusalKind,
    detail: Cow<'static, str>,
}

impl Refusal {
    pub const fn new(kind: RefusalKind, detail: &'static str) -> Self {
        Refusal { kind, detail: Cow::Borrowed(detail) }
    }
    pub fn owned(kind: RefusalKind, detail: impl Into<String>) -> Self {
        Refusal { kind, detail: Cow::Owned(detail.into()) }
    }
    pub const fn kind(&self) -> RefusalKind {
        self.kind
    }
    pub fn detail(&self) -> &str {
        &self.detail
    }
}

pub type Refused<T> = Result<T, Refusal>;
