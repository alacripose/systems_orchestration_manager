//! Dual-signed Ed25519 envelopes and BLAKE3 digests, the same shape the family door uses.
use ed25519_dalek::{Signature, Signer, SigningKey, Verifier, VerifyingKey};
use serde::{Deserialize, Serialize};

/// One claim bound to two distinct Ed25519 signers.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct Envelope {
    pub claim: String,
    pub digest: String,
    pub signers: Vec<String>,
    pub signatures: Vec<String>,
}

pub fn hex(bytes: &[u8]) -> String {
    let mut out = String::with_capacity(bytes.len() * 2);
    for byte in bytes {
        out.push_str(&format!("{byte:02x}"));
    }
    out
}

pub fn unhex(text: &str) -> Option<Vec<u8>> {
    if text.len() % 2 != 0 {
        return None;
    }
    (0..text.len())
        .step_by(2)
        .map(|index| u8::from_str_radix(&text[index..index + 2], 16).ok())
        .collect()
}

pub fn digest_hex(bytes: &[u8]) -> String {
    hex(blake3::hash(bytes).as_bytes())
}

pub fn digest_prefixed(bytes: &[u8]) -> String {
    format!("blake3:{}", blake3::hash(bytes).to_hex())
}

pub fn signing_key(path: &str) -> Result<SigningKey, String> {
    let text = std::fs::read_to_string(path).map_err(|_| "key-absent".to_string())?;
    let trimmed = text.trim();
    if trimmed.len() != 64 {
        return Err("key-malformed".to_string());
    }
    let seed_bytes = unhex(trimmed).ok_or_else(|| "key-malformed".to_string())?;
    let seed: [u8; 32] = seed_bytes.try_into().map_err(|_| "key-malformed".to_string())?;
    Ok(SigningKey::from_bytes(&seed))
}

pub fn public_hex(key: &SigningKey) -> String {
    hex(key.verifying_key().as_bytes())
}

pub fn sign(claim: &str, key_a: &SigningKey, key_b: &SigningKey) -> Envelope {
    let signatures = vec![
        hex(&key_a.sign(claim.as_bytes()).to_bytes()),
        hex(&key_b.sign(claim.as_bytes()).to_bytes()),
    ];
    Envelope {
        claim: claim.to_string(),
        digest: digest_hex(claim.as_bytes()),
        signers: vec![public_hex(key_a), public_hex(key_b)],
        signatures,
    }
}

pub fn verify(envelope: &Envelope) -> Result<String, &'static str> {
    if digest_hex(envelope.claim.as_bytes()) != envelope.digest {
        return Err("envelope-tampered");
    }
    if envelope.signatures.len() != 2 || envelope.signers.len() != 2 {
        return Err("signature-absent");
    }
    if envelope.signers[0] == envelope.signers[1] {
        return Err("signature-not-dual");
    }
    for (index, key_hex) in envelope.signers.iter().enumerate() {
        let key_bytes = unhex(key_hex).ok_or("signature-malformed")?;
        let key_array: [u8; 32] = key_bytes.try_into().map_err(|_| "signature-malformed")?;
        let key = VerifyingKey::from_bytes(&key_array).map_err(|_| "signature-malformed")?;
        let signature_bytes = unhex(&envelope.signatures[index]).ok_or("signature-malformed")?;
        let signature = Signature::from_slice(&signature_bytes).map_err(|_| "signature-malformed")?;
        key.verify(envelope.claim.as_bytes(), &signature)
            .map_err(|_| "signature-invalid")?;
    }
    Ok(format!("{} signed by 2 distinct keys", envelope.digest))
}

/// Verify against the pinned family signer keys, not just the keys the envelope names.
pub fn verify_for_family(envelope: &Envelope, expected: &[String]) -> Result<String, &'static str> {
    let mut got = envelope.signers.clone();
    got.sort();
    let mut want = expected.to_vec();
    want.sort();
    if got != want {
        return Err("mail-signer-not-family");
    }
    verify(envelope)
}

pub fn utc_now_iso() -> String {
    let seconds = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|elapsed| elapsed.as_secs())
        .unwrap_or(0);
    let days = seconds / 86_400;
    let rest = seconds % 86_400;
    let (hour, minute, second) = (rest / 3_600, (rest % 3_600) / 60, rest % 60);
    let z = days as i64 + 719_468;
    let era = if z >= 0 { z } else { z - 146_096 } / 146_097;
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let mut year = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let day = doy - (153 * mp + 2) / 5 + 1;
    let month = if mp < 10 { mp + 3 } else { mp - 9 };
    if month <= 2 {
        year += 1;
    }
    format!("{year:04}-{month:02}-{day:02}T{hour:02}:{minute:02}:{second:02}Z")
}
