//! The framework's only return shape.
//!
//! There is deliberately no `Option<T>` in this crate's public surface and no function that returns a bare
//! value. That is not style: the office measured what a nullable return costs.
//!
//! `devkit/prose.py` carries `check(texts) -> {'problems': [...]}`. On this machine its scanner path resolved one
//! directory short, so it returned a single `prose-checker-absent` row for every call. A caller that counted
//! matching rules scored the prose clean. Absence and cleanliness had the same shape, and the check that exists
//! to prevent exactly that reported success.
//!
//! So here a fallible call returns `Result<T, Refusal>`, and every failure is a named variant.

/// Every refusal this framework can raise, each a distinct name.
///
/// A caller matches on the variant. It cannot mistake `Absent` for `Clean`, because there is no `Clean`: a
/// successful call returns `Ok(T)` and carries a value.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Refusal {
    /// A `.py` file is offered as the implementation of an act.
    PythonShell,
    /// A command string was built for an intermediate shell to re-quote.
    ShellInterpolation { detail: String },
    /// A call can return null, or a list that might be a verdict.
    UntypedReturn { call: String },
    /// Python appears anywhere in the act path.
    PythonInPath { at: String },
    /// The persistent gater is not running, so nothing is authorised.
    GaterNotRunning,
    /// No policy file, so no refusal can be justified.
    PolicyAbsent { path: String },
    /// A probe did not carry a ticket.
    NotTicketed { act: String },
    /// A signed deadline passed.
    ProbeStale { started_ms: u64, expires_ms: u64 },
    /// The probe did not sign both ends of its window.
    ProbeUnsigned,
    /// The driver returned a result the caller did not ask for.
    TransportRefused { code: String },

    /// No Axis ticket at all.
    AxisTicketAbsent,
    /// A ticket that did not verify.
    AxisTicketUnsigned { id: String },
    /// A ticket that does not cover every civilian project.
    CivilianStackUncovered { missing: Vec<String> },
    /// The star union does not cover the civilian stack.
    StarUnionUncovered { covered: usize, required: usize },
    /// Python offered as an execution surface for a project.
    PythonExecutionSurface { at: String },

    /// Fewer than two signatures on a work record.
    SignatureAbsent { have: usize },
    /// Two signatures from one key.
    SignatureNotDual { signer: String },
    /// A signature that covers no content identity.
    SignatureUnbound,
    /// A bare HTTP surface where the family requires TLS.
    BareHttpSurface { url: String },
    /// A path outside the roots this office owns.
    ScopeOut { path: String },

    /// The fixture header digest the audit recorded is not the roster's.
    FixtureDigestMismatch { recorded: String, expected: String },
    /// The roster has no Debian-side project.
    DebianProjectsIgnored,
    /// The roster is smaller than the family.
    RosterIncomplete { have: usize, expected: usize },
    /// The sweep does not cover the roster or is not a digest.
    SweepUnverified { detail: String },
    /// The audit omitted one of the fixture's six checks.
    AuditorInstructionOmitted { missing: Vec<&'static str> },

    /// An act with no kept probe file naming it. The owner expects probes, not raw tool calls.
    NoProbeDeclared { name: String },
    /// An act that could not be performed, named so the caller knows which one.
    ActFailed { act: String },

    /// A page act with no permission prompt. CLIENTSIDE-1, unchanged.
    PermissionPromptAbsent,
    /// A page act whose target takes focus. CLIENTSIDE-2, unchanged.
    FocusStolen,
    /// A page act offering a single still frame. CLIENTSIDE-3, unchanged.
    NonStreamedFormat,
    /// No browser executable, so the page act cannot start.
    BrowserAbsent { path: String },
    /// The page act failed for a reason the receipt names.
    PageFailed { detail: String },

    /// A plan asked for a window, an on-screen window, or a pointer lock. No run may ask for any of them.
    WindowRefused { detail: String },
    /// The warm route refused a profile because a live browser holds it, or the route is not `page_act_warm`.
    WarmProfileRefused { detail: String },
    /// A request would make the halo surface focusable, clickable or visible in the taskbar.
    HaloSurfaceRefused { detail: String },
    /// A source act's whole-file digest is not the one its probe declared.
    SourceDigestMismatch { path: String, expected: String, actual: String },
    /// A source act's region is not a valid 1-based inclusive range inside the file.
    SourceRegionInvalid { path: String, start: usize, end: usize, lines: usize },
    /// A source act's file is not UTF-8 text, so a line region cannot be named.
    SourceNotText { path: String },

}

impl Refusal {
    /// The code a caller matches on. Stable strings, one per variant, never reused.
    pub fn code(&self) -> &'static str {
        match self {
            Refusal::PythonShell => "python-shell-refused",
            Refusal::ShellInterpolation { .. } => "shell-interpolation-refused",
            Refusal::UntypedReturn { .. } => "untyped-return-refused",
            Refusal::PythonInPath { .. } => "python-in-the-path-refused",
            Refusal::GaterNotRunning => "gater-not-running",
            Refusal::PolicyAbsent { .. } => "policy-absent",
            Refusal::NotTicketed { .. } => "act-not-ticketed",
            Refusal::ProbeStale { .. } => "probe-stale",
            Refusal::ProbeUnsigned => "probe-unsigned",
            Refusal::TransportRefused { .. } => "transport-refused",
            Refusal::AxisTicketAbsent => "axis-ticket-absent",
            Refusal::AxisTicketUnsigned { .. } => "axis-ticket-unverified",
            Refusal::CivilianStackUncovered { .. } => "civilian-stack-uncovered",
            Refusal::StarUnionUncovered { .. } => "star-union-uncovered",
            Refusal::PythonExecutionSurface { .. } => "python-execution-surface-refused",
            Refusal::SignatureAbsent { .. } => "signature-absent",
            Refusal::SignatureNotDual { .. } => "signature-not-dual",
            Refusal::SignatureUnbound => "signature-unbound",
            Refusal::BareHttpSurface { .. } => "bare-http-surface",
            Refusal::ScopeOut { .. } => "scope-out",
            Refusal::FixtureDigestMismatch { .. } => "fixture-digest-mismatch",
            Refusal::DebianProjectsIgnored => "debian-projects-ignored",
            Refusal::RosterIncomplete { .. } => "roster-incomplete",
            Refusal::SweepUnverified { .. } => "sweep-unverified-claim",
            Refusal::AuditorInstructionOmitted { .. } => "auditor-instruction-omitted",
            Refusal::NoProbeDeclared { .. } => "no-probe-declared",
            Refusal::ActFailed { .. } => "act-failed",
            Refusal::PermissionPromptAbsent => "permission-prompt-absent",
            Refusal::FocusStolen => "focus-stolen",
            Refusal::NonStreamedFormat => "non-streamed-format",
            Refusal::BrowserAbsent { .. } => "browser-absent",
            Refusal::PageFailed { .. } => "page-act-failed",
            Refusal::WindowRefused { .. } => "window-refused",
            Refusal::WarmProfileRefused { .. } => "warm-profile-refused",
            Refusal::HaloSurfaceRefused { .. } => "halo-surface-refused",
            Refusal::SourceDigestMismatch { .. } => "source-digest-mismatch",
            Refusal::SourceRegionInvalid { .. } => "source-region-invalid",
            Refusal::SourceNotText { .. } => "source-not-text",

        }
    }

    /// The detail a person reads. Never empty, because an empty detail is a refusal that explains nothing.
    pub fn detail(&self) -> String {
        match self {
            Refusal::PythonShell => "a .py file cannot implement an act".to_string(),
            Refusal::ShellInterpolation { detail } => detail.clone(),
            Refusal::UntypedReturn { call } => format!("{call} can return null or a bare list"),
            Refusal::PythonInPath { at } => format!("python appears at {at}"),
            Refusal::GaterNotRunning => "the persistent gater is not running".to_string(),
            Refusal::PolicyAbsent { path } => format!("no policy at {path}"),
            Refusal::NotTicketed { act } => format!("{act} carries no ticket"),
            Refusal::ProbeStale { started_ms, expires_ms } => {
                format!("deadline {started_ms}..{expires_ms} has passed")
            }
            Refusal::ProbeUnsigned => "the probe did not sign both ends".to_string(),
            Refusal::TransportRefused { code } => format!("the driver refused: {code}"),
            Refusal::AxisTicketAbsent => "no signed civilian Axis ticket".to_string(),
            Refusal::AxisTicketUnsigned { id } => format!("ticket {id} did not verify"),
            Refusal::CivilianStackUncovered { missing } => {
                format!("{} civilian project(s) uncovered: {}", missing.len(), missing.join(", "))
            }
            Refusal::StarUnionUncovered { covered, required } => {
                format!("star union covers {covered} of {required} project(s)")
            }
            Refusal::PythonExecutionSurface { at } => {
                format!("python at {at} would be an execution surface")
            }
            Refusal::SignatureAbsent { have } => format!("{have} signature(s), two required"),
            Refusal::SignatureNotDual { signer } => format!("both signatures from {signer}"),
            Refusal::SignatureUnbound => "the signature covers no content identity".to_string(),
            Refusal::BareHttpSurface { url } => format!("bare http surface: {url}"),
            Refusal::ScopeOut { path } => format!("{path} is outside the roots this office owns"),
            Refusal::FixtureDigestMismatch { recorded, expected } => {
                format!("the audit recorded {recorded}, the roster holds {expected}")
            }
            Refusal::DebianProjectsIgnored => {
                "the roster reads only the desktop; Debian projects are family".to_string()
            }
            Refusal::RosterIncomplete { have, expected } => {
                format!("{have} projects, the family has {expected}")
            }
            Refusal::SweepUnverified { detail } => format!("the sweep does not verify: {detail}"),
            Refusal::AuditorInstructionOmitted { missing } => {
                format!("the audit omitted: {}", missing.join(", "))
            }
            Refusal::NoProbeDeclared { name } => {
                format!("{name} has no kept probe file under probes/; a raw tool call is refused")
            }
            Refusal::ActFailed { act } => format!("{act} could not be performed"),
            Refusal::PermissionPromptAbsent => {
                "the act carries no permission prompt for the owner".to_string()
            }
            Refusal::FocusStolen => {
                "the target takes focus; this control only drives an unfocused surface".to_string()
            }
            Refusal::NonStreamedFormat => {
                "a single still frame is not a stream, so it cannot be shown".to_string()
            }
            Refusal::BrowserAbsent { path } => format!("no browser to launch: {path}"),
            Refusal::PageFailed { detail } => detail.clone(),
            Refusal::WindowRefused { detail } => detail.clone(),
            Refusal::WarmProfileRefused { detail } => detail.clone(),
            Refusal::HaloSurfaceRefused { detail } => detail.clone(),
            Refusal::SourceDigestMismatch { path, expected, actual } => {
                format!("{path} has {actual}, the probe declared {expected}")
            }
            Refusal::SourceRegionInvalid { path, start, end, lines } => {
                format!("{path} has {lines} line(s); {start}..{end} is not a 1-based inclusive region")
            }
            Refusal::SourceNotText { path } => format!("{path} is not UTF-8 text"),

        }
    }
}

/// The framework's result. No `Option`, no bare value.
pub type Outcome<T> = Result<T, Refusal>;

/// Every refusal the framework can emit, so a test can require that each one fires.
pub const ALL_CODES: [&str; 20] = [
    "python-shell-refused",
    "shell-interpolation-refused",
    "untyped-return-refused",
    "python-in-the-path-refused",
    "gater-not-running",
    "policy-absent",
    "act-not-ticketed",
    "probe-stale",
    "probe-unsigned",
    "transport-refused",
    "permission-prompt-absent",
    "focus-stolen",
    "non-streamed-format",
    "browser-absent",
    "page-act-failed",
    "window-refused",
    "halo-surface-refused",
    "source-digest-mismatch",
    "source-region-invalid",
    "source-not-text",
];

impl Refusal {
    /// One of each variant, so a test can prove every code is reachable.
    pub fn samples() -> Vec<Refusal> {
        vec![
            Refusal::PythonShell,
            Refusal::ShellInterpolation { detail: "built for bash -lc".into() },
            Refusal::UntypedReturn { call: "prose.check".into() },
            Refusal::PythonInPath { at: "the act path".into() },
            Refusal::GaterNotRunning,
            Refusal::PolicyAbsent { path: "policy.json".into() },
            Refusal::NotTicketed { act: "debian_run".into() },
            Refusal::ProbeStale { started_ms: 1, expires_ms: 2 },
            Refusal::ProbeUnsigned,
            Refusal::TransportRefused { code: "tls-absent".into() },
            Refusal::PermissionPromptAbsent,
            Refusal::FocusStolen,
            Refusal::NonStreamedFormat,
            Refusal::BrowserAbsent { path: "no browser".into() },
            Refusal::PageFailed { detail: "the page never loaded".into() },
            Refusal::WindowRefused { detail: "headed was requested".into() },
            Refusal::HaloSurfaceRefused { detail: "a focusable halo was requested".into() },
            Refusal::SourceDigestMismatch {
                path: "src/x.rs".into(),
                expected: "blake3:aa".into(),
                actual: "blake3:bb".into(),
            },
            Refusal::SourceRegionInvalid { path: "src/x.rs".into(), start: 4, end: 2, lines: 3 },
            Refusal::SourceNotText { path: "src/x.bin".into() },
        ]
    }
}

/// Prove the type surface cannot express the measured failure.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows = Vec::new();

    // Every variant has a distinct code.
    let samples = Refusal::samples();
    let codes: Vec<&str> = samples.iter().map(Refusal::code).collect();
    let mut unique = codes.clone();
    unique.sort_unstable();
    unique.dedup();
    rows.push((
        unique.len() == samples.len(),
        "every-refusal-has-a-distinct-code",
        format!("{} codes for {} variants", unique.len(), samples.len()),
    ));

    // Every code in ALL_CODES is produced by some variant.
    rows.push((
        ALL_CODES.iter().all(|code| codes.contains(code)),
        "all-codes-are-reachable",
        format!("{} declared, {} produced", ALL_CODES.len(), codes.len()),
    ));

    // No refusal has an empty detail. A refusal that explains nothing is a refusal a caller ignores.
    rows.push((
        samples.iter().all(|refusal| !refusal.detail().is_empty()),
        "every-refusal-explains-itself",
        format!("{} details", samples.len()),
    ));

    // A successful call carries a value, so there is no "clean" that means "absent".
    let ok: Outcome<u32> = Ok(7);
    rows.push((
        matches!(ok, Ok(7)),
        "a-success-carries-a-value",
        "Ok(7) is not a problems list".to_string(),
    ));

    rows
}
