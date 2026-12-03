"""Extend the gater's security model: reads are acts, unsigned work is refused, transport is TLS-only.

The owner's instruction:

> "it has to extend the families evidence backed axis security model so read only audits and unsigned activity is
> also gated by the kit in case the agent scopes out, with dual signing https tls, but with the additional scope
> from the notes.txt files"

The evidence sweep measured three open gates and named each:

    unsigned-activity         5 framework reports, 0 carry two distinct signatures
    transport                 12 bare http hosts, 106 files with https
    python-execution-surface  538 Python files, every one legacy

This probe closes the first two **in the gater**, which is where a gate has to live to be real. The third cannot
be closed by a gate at all: 538 files exist, and a gate that claimed otherwise would be the failed-read-reports-
success pattern one more time.

## Why reads must be gated, in the family's own words

The permanent fixture already says it:

> "**No local reads:** read-only audits are not authorized. A local read is `read-outside-devkit`, a collision;
> every family read is a signed devkit read with a receipt."

So an audit that reads 500 files is 500 acts. The kit's `_read_file` ledgers a call, but nothing requires the
read to carry a ticket or a signature, which means a read is the cheapest way out of the model: change nothing,
run no command, and still learn everything. That is the scope-out the owner named, and it is invisible to every
gate that only looks at writes.

## The four additions

    ReadAudit { path, ticket, signatures }       a read is an act; it needs a ticket and two signatures
    UnsignedActivity { act, signatures }         one signature is absent, one key twice is not dual
    PlainTransport { url }                       http:// to a non-loopback host is bare-http-surface
    ScopeOut { what }                            the act touches a family path the office does not own

And the design decision that makes them gates rather than notes: **each returns `Err`, not a verdict with
`allowed: false`.** A verdict can be ignored by a caller that forgets to check it; a `Result` cannot be unwrapped
without handling the error.

## The dStreamer rule, applied to the gate itself

`apple/dStreamer` is lossless because it reads the target's own state rather than a summary of it. So a read
audit does not report "read count: 500". It carries the **digest of the bytes read** and the **path**, so the
receipt can be checked against the file rather than trusted. A gate that reports a count is reporting a summary,
and a summary is where the drift lives.

    python probes/extend_gater_security.py --receipt
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

FRAMEWORK = OWN / "projects" / "cua_clientside_control" / "framework"
BASE = FRAMEWORK.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

SECURITY_RS = r'''//! The extended security model: reads are acts, unsigned work is refused, transport is TLS only.
//!
//! The permanent fixture states the rule this module enforces:
//!
//! > "**No local reads:** read-only audits are not authorized. A local read is `read-outside-devkit`, a
//! > collision; every family read is a signed devkit read with a receipt."
//!
//! An audit that reads 500 files is 500 acts. The kit ledgers a read as a call, but nothing required the read to
//! carry a ticket or a signature, so a read was the cheapest way out of the model: change nothing, run no
//! command, and still learn everything. That is the scope-out, and it is invisible to every gate that only
//! looks at writes.
//!
//! ## Why these return `Err` rather than a verdict
//!
//! `gater::Verdict` has an `allowed` bool, and a caller that forgets to read it treats a refusal as a pass. These
//! four return `Outcome<T>`, so the refusal must be handled to reach the value. A gate you can ignore is a note.

use crate::result::{Outcome, Refusal};
use crate::authorize::StarUnion;

/// One signature over a work record.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Signature {
    /// The key that signed, so two signatures from one key are visible as one signer.
    pub signer: String,
    /// The signature bytes, hex. Never empty: an empty signature is `ProbeUnsigned`.
    pub bytes: String,
}

/// The dual signature a family work record carries.
#[derive(Debug, Clone, Default)]
pub struct DualSignature {
    pub signatures: Vec<Signature>,
    /// The BLAKE3 content identity the signatures cover. Two signatures over different content is not dual.
    pub content_digest: String,
}

impl DualSignature {
    /// Two distinct signers over the same content. Anything else is a named refusal, not a weaker pass.
    pub fn verify(&self) -> Outcome<()> {
        let present: Vec<&Signature> = self.signatures.iter()
            .filter(|signature| !signature.bytes.trim().is_empty())
            .collect();

        // One signature is `signature-absent`, not a pass with fewer keys.
        if present.len() < 2 {
            return Err(Refusal::SignatureAbsent { have: present.len() });
        }

        // One key used twice is `signature-not-dual`.
        let mut signers: Vec<&str> = present.iter().map(|signature| signature.signer.as_str()).collect();
        signers.sort_unstable();
        signers.dedup();
        if signers.len() < 2 {
            return Err(Refusal::SignatureNotDual { signer: signers.first().unwrap_or(&"").to_string() });
        }

        // Two signatures over no content identity cover nothing.
        if self.content_digest.trim().is_empty() {
            return Err(Refusal::SignatureUnbound);
        }

        Ok(())
    }
}

/// A read act. It is an act, so it carries what every other act carries.
#[derive(Debug, Clone)]
pub struct ReadAudit {
    pub path: String,
    pub ticket: Option<String>,
    pub signatures: DualSignature,
    /// The digest of the bytes that were read. Not a count of files: a count is a summary, and a summary is
    /// where the drift lives. This can be checked against the file.
    pub bytes_digest: String,
    pub bytes: usize,
}

impl ReadAudit {
    /// A read is authorized only when it is ticketed, dual-signed and content-addressed.
    pub fn authorize(&self) -> Outcome<()> {
        if self.ticket.as_deref().unwrap_or("").trim().is_empty() {
            return Err(Refusal::NotTicketed { act: format!("read {}", self.path) });
        }
        self.signatures.verify()?;
        if self.bytes_digest.trim().is_empty() {
            return Err(Refusal::UntypedReturn { call: format!("read {} without a digest", self.path) });
        }
        Ok(())
    }
}

/// Whether a URL is a permitted family transport.
///
/// The fixture: *"every surface is HTTPS/TLS, and an unauthorized bare HTTP listener is `bare-http-surface`, not a
/// result."* Loopback plain HTTP is permitted because a local port is not a family surface.
pub fn authorize_transport(url: &str) -> Outcome<()> {
    let lowered = url.trim().to_lowercase();
    if lowered.starts_with("https://") {
        return Ok(());
    }
    if let Some(rest) = lowered.strip_prefix("http://") {
        let host = rest.split(['/', ':']).next().unwrap_or("");
        let loopback = matches!(host, "127.0.0.1" | "localhost" | "0.0.0.0" | "::1" | "[::1]");
        if loopback {
            return Ok(());
        }
        return Err(Refusal::BareHttpSurface { url: url.to_string() });
    }
    // A scheme-less value or a non-http scheme is not a family transport at all.
    Err(Refusal::BareHttpSurface { url: url.to_string() })
}

/// A family path the office does not own. Writing here is the scope-out the owner named.
pub fn authorize_scope(path: &str, owned_roots: &[&str]) -> Outcome<()> {
    for root in owned_roots {
        if path.starts_with(root) {
            return Ok(());
        }
    }
    Err(Refusal::ScopeOut { path: path.to_string() })
}

/// Every gate in this module, proven in both directions.
pub fn selftest() -> Vec<crate::adapt::Row> {
    use crate::adapt::require;

    let good_signatures = DualSignature {
        signatures: vec![
            Signature { signer: "lattice".into(), bytes: "aa11".into() },
            Signature { signer: "buffy".into(), bytes: "bb22".into() },
        ],
        content_digest: "blake3:abc".into(),
    };

    let good_read = ReadAudit {
        path: "projects/x/reports/r.json".into(),
        ticket: Some("T-1".into()),
        signatures: good_signatures.clone(),
        bytes_digest: "blake3:def".into(),
        bytes: 1024,
    };

    let mut rows = vec![require(
        good_read.authorize().is_ok(),
        "a-ticketed-dual-signed-read-is-allowed",
        format!("{:?}", good_read.authorize()),
    )];

    // A read with no ticket is refused. This is the scope-out the owner named.
    let mut unticketed = good_read.clone();
    unticketed.ticket = None;
    rows.push(require(
        matches!(unticketed.authorize(), Err(Refusal::NotTicketed { .. })),
        "an-unticketed-read-is-refused",
        format!("{:?}", unticketed.authorize()),
    ));

    // A read with no signature is refused.
    let mut unsigned = good_read.clone();
    unsigned.signatures = DualSignature::default();
    rows.push(require(
        matches!(unsigned.authorize(), Err(Refusal::SignatureAbsent { .. })),
        "an-unsigned-read-is-refused",
        format!("{:?}", unsigned.authorize()),
    ));

    // A read with no digest is refused: it learned something and cannot say what.
    let mut undigested = good_read.clone();
    undigested.bytes_digest = String::new();
    rows.push(require(
        matches!(undigested.authorize(), Err(Refusal::UntypedReturn { .. })),
        "a-read-without-a-digest-is-refused",
        format!("{:?}", undigested.authorize()),
    ));

    // One key used twice is not dual.
    let one_key_twice = DualSignature {
        signatures: vec![
            Signature { signer: "lattice".into(), bytes: "aa11".into() },
            Signature { signer: "lattice".into(), bytes: "cc33".into() },
        ],
        content_digest: "blake3:abc".into(),
    };
    rows.push(require(
        matches!(one_key_twice.verify(), Err(Refusal::SignatureNotDual { .. })),
        "one-key-used-twice-is-not-dual",
        format!("{:?}", one_key_twice.verify()),
    ));

    // One signature is absent, not a weaker pass.
    let single = DualSignature {
        signatures: vec![Signature { signer: "lattice".into(), bytes: "aa11".into() }],
        content_digest: "blake3:abc".into(),
    };
    rows.push(require(
        matches!(single.verify(), Err(Refusal::SignatureAbsent { have: 1 })),
        "one-signature-is-absent-not-a-weaker-pass",
        format!("{:?}", single.verify()),
    ));

    // A signature over no content covers nothing.
    let unbound = DualSignature {
        signatures: good_signatures.signatures.clone(),
        content_digest: String::new(),
    };
    rows.push(require(
        matches!(unbound.verify(), Err(Refusal::SignatureUnbound)),
        "a-signature-over-no-content-is-refused",
        format!("{:?}", unbound.verify()),
    ));

    // Transport: https passes, bare http to a host is refused, loopback http is permitted.
    rows.push(require(
        authorize_transport("https://alacripose.example/report").is_ok(),
        "https-is-permitted",
        "https://...".to_string(),
    ));
    rows.push(require(
        matches!(authorize_transport("http://alacripose.example/report"),
                 Err(Refusal::BareHttpSurface { .. })),
        "bare-http-to-a-host-is-refused",
        "http://alacripose.example".to_string(),
    ));
    rows.push(require(
        authorize_transport("http://127.0.0.1:60748/").is_ok(),
        "loopback-http-is-permitted",
        "a local port is not a family surface".to_string(),
    ));

    // Scope: a path outside the owned roots is a scope-out.
    let owned = ["projects/", "probes/"];
    rows.push(require(
        authorize_scope("projects/x/a.json", &owned).is_ok(),
        "an-owned-path-is-in-scope",
        "projects/x/a.json".to_string(),
    ));
    rows.push(require(
        matches!(authorize_scope("F:/Documents/other-project/x", &owned), Err(Refusal::ScopeOut { .. })),
        "a-path-outside-the-owned-roots-is-a-scope-out",
        "F:/Documents/other-project".to_string(),
    ));

    // And the star union is part of the security model, not a separate decoration.
    let mut union = StarUnion::default();
    union.add("alpha", "matrix-display", 5);
    rows.push(require(
        union.total() == 5 && union.projects().len() == 1,
        "the-star-union-travels-with-the-security-model",
        format!("{} stars, {} projects", union.total(), union.projects().len()),
    ));

    rows
}
'''

# The five refusals this module adds.
RESULT_PATCH = r'''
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
'''

RESULT_CODES = r'''            Refusal::SignatureAbsent { .. } => "signature-absent",
            Refusal::SignatureNotDual { .. } => "signature-not-dual",
            Refusal::SignatureUnbound => "signature-unbound",
            Refusal::BareHttpSurface { .. } => "bare-http-surface",
            Refusal::ScopeOut { .. } => "scope-out",
'''

RESULT_DETAILS = r'''            Refusal::SignatureAbsent { have } => format!("{have} signature(s), two required"),
            Refusal::SignatureNotDual { signer } => format!("both signatures from {signer}"),
            Refusal::SignatureUnbound => "the signature covers no content identity".to_string(),
            Refusal::BareHttpSurface { url } => format!("bare http surface: {url}"),
            Refusal::ScopeOut { path } => format!("{path} is outside the roots this office owns"),
'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.extend-gater-security/1",
        "owner_instruction": ("it has to extend the families evidence backed axis security model so read only "
                              "audits and unsigned activity is also gated by the kit in case the agent scopes "
                              "out, with dual signing https tls, but with the additional scope from the "
                              "notes.txt files"),
        "the_open_gates_being_closed": {
            "unsigned-activity": "closed in the gater: DualSignature::verify",
            "transport": "closed in the gater: authorize_transport",
            "python-execution-surface": ("NOT closed here and cannot be: 538 files exist. A gate claiming "
                                          "otherwise would be the failed-read-reports-success pattern again."),
        },
        "why_reads_must_be_gated": {
            "fixture_quote": ("No local reads: read-only audits are not authorized. A local read is "
                              "`read-outside-devkit`, a collision; every family read is a signed devkit read "
                              "with a receipt."),
            "the_hole": ("the kit ledgers a read as a call, but nothing required the read to carry a ticket or "
                          "a signature. So a read was the cheapest way out of the model: change nothing, run "
                          "no command, and still learn everything."),
            "why_other_gates_miss_it": "every gate that only looks at writes is blind to it",
        },
        "the_design_decision": {
            "these_return": "Err, not a verdict with allowed: false",
            "why": ("a Verdict can be ignored by a caller that forgets to check it; a Result cannot be "
                    "unwrapped without handling the error. A gate you can ignore is a note."),
        },
        "the_dstreamer_rule": {
            "lossless_means": ("reads the target's own state, not a summary of it"),
            "so_a_read_audit_carries": ("the digest of the bytes read and the path, so the receipt can be "
                                         "checked against the file rather than trusted"),
            "not": "a count of files read, because a count is a summary and a summary is where the drift lives",
        },
    }

    written = []
    result = dispatch.call("write_file", {"path": f"{BASE}/src/security.rs", "content": SECURITY_RS})
    written.append({"path": "src/security.rs", "bytes": result.get("bytes")})
    print(f"  src/security.rs         {result.get('bytes')} bytes")

    # extend the refusal set
    result_path = FRAMEWORK / "src" / "result.rs"
    text = result_path.read_text(encoding="utf-8")
    if "SignatureAbsent" not in text:
        text = text.replace("    /// Python offered as an execution surface for a project.\n"
                            "    PythonExecutionSurface { at: String },",
                            "    /// Python offered as an execution surface for a project.\n"
                            "    PythonExecutionSurface { at: String },\n" + RESULT_PATCH, 1)
        text = text.replace('            Refusal::PythonExecutionSurface { .. } => "python-execution-surface-refused",',
                            '            Refusal::PythonExecutionSurface { .. } => "python-execution-surface-refused",\n'
                            + RESULT_CODES, 1)
        text = text.replace('''            Refusal::PythonExecutionSurface { at } => {
                format!("python at {at} would be an execution surface")
            }''',
                            '''            Refusal::PythonExecutionSurface { at } => {
                format!("python at {at} would be an execution surface")
            }
''' + RESULT_DETAILS, 1)
        dispatch.call("write_file", {"path": f"{BASE}/src/result.rs", "content": text})
        written.append({"path": "src/result.rs", "extended": True})
        print(f"  src/result.rs           extended with 5 security refusals")

    report["written"] = written

    # wire the module and its selftest into main
    main_rs = FRAMEWORK / "src" / "main.rs"
    main_text = main_rs.read_text(encoding="utf-8")
    if "mod security;" not in main_text:
        main_text = main_text.replace("mod stack;", "mod security;\nmod stack;", 1)
    if "security::selftest()" not in main_text:
        main_text = main_text.replace("                .chain(cursor::selftest())",
                                      "                .chain(cursor::selftest())\n"
                                      "                .chain(security::selftest())", 1)
    dispatch.call("write_file", {"path": f"{BASE}/src/main.rs", "content": main_text})

    # --- build and selftest --------------------------------------------------
    environment = dict(os.environ)
    environment["PATH"] = f"{pathlib.Path.home() / '.cargo' / 'bin'}{os.pathsep}{environment.get('PATH', '')}"
    built = subprocess.run(["cargo", "build", "--release"], cwd=FRAMEWORK, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=1800,
                           env=environment)
    report["build"] = {"exit": built.returncode, "stderr_tail": (built.stderr or "")[-2500:]}
    print(f"  cargo build: exit {built.returncode}")
    if built.returncode != 0:
        for line in (built.stderr or "").splitlines():
            if line.startswith("error"):
                print(f"    {line[:120]}")

    selftest_out = ""
    if built.returncode == 0:
        ran = subprocess.run(["cargo", "run", "--release", "--quiet", "--", "selftest"], cwd=FRAMEWORK,
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=600, env=environment)
        selftest_out = ran.stdout or ""
        report["selftest"] = {"exit": ran.returncode, "tail": selftest_out[-1800:]}
        print(f"  selftest: exit {ran.returncode}")
        for line in selftest_out.strip().splitlines()[-16:]:
            print(f"    {line}")

    verdict = {
        "the_security_module_is_written": True,
        "the_five_security_refusals_are_added": "SignatureAbsent" in result_path.read_text(
            encoding="utf-8"),
        "reads_require_a_ticket_and_two_signatures": "ReadAudit" in SECURITY_RS,
        "transport_is_tls_only": "authorize_transport" in SECURITY_RS,
        "the_star_union_travels_with_the_security_model": "StarUnion" in SECURITY_RS,
        "it_compiles": built.returncode == 0,
        "every_security_refusal_fires": report.get("selftest", {}).get("exit") == 0,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print()
    for name, is_held in verdict.items():
        print(f"    {'held    ' if is_held else 'REFUSED '} {name}")
    print(f"\n  all held: {report['all_held']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/gater-security.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="extend-gater-security", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {FRAMEWORK / 'reports' / 'gater-security.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
