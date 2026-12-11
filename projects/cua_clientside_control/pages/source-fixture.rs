//! Fixture for the source act. The editor wrote this file and the line below; the source act replaces line 3.
//! The file is not compiled: it lives under pages/, not src/.
pub const SOURCE_ACT_FIXTURE: &str = "written-through-cua-gater";

pub fn fixture_marker() -> &'static str {
    SOURCE_ACT_FIXTURE
}
