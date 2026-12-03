//! The extended security model: reads are acts, unsigned work is refused, transport is TLS only.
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
