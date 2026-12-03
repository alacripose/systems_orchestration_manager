//! The devkit's `nvbridge` path: measured, not assumed either way.
//!
//! `orchestration-devkit/src/stack.rs` names `nvbridge` as one of the six family
//! components and states the join `Shokado SPIR-V -> nvbridge renderer` as
//! `NotJoined`. That constant is **not** what this project restates, for two
//! measured reasons:
//!
//! - `projects/cua_clientside_control/reports/shokado-nvbridge.json` measured
//!   `vkCreateShaderModule VK_SUCCESS` and `vkCreatePipelineLayout VK_SUCCESS`
//!   for a Shokado module on `Microsoft Direct3D12 (NVIDIA GeForce RTX 2070
//!   SUPER) api 1.2.305, dzn=1`. The driver *does* accept the module, so
//!   "not joined" is wider than the measurement.
//! - `projects/cua_clientside_control/reports/dzn-gap.json` measured the
//!   narrower fact that Dzn is Vulkan 1.2 while the target renderer references
//!   1.3 plus ray tracing, so the *1.3 features* are not joined. A module
//!   accepted at 1.2 says nothing about 1.3 features.
//!
//! Buffy recorded the devkit's wider constant as
//! `shokado-join-understated` in `orchestration-devkit/evidence/ledger.jsonl`.
//! So the state this renderer reports is read from the receipt of its own run,
//! `reports/shokado-nvbridge.json`, and a missing receipt is a refusal by name
//! rather than a default: "not measured" and "not joined" are different results.
//!
//! ## What the renderer itself cannot do
//!
//! Draw in process. The driver that was measured is
//! `/usr/lib/x86_64-linux-gnu/libvulkan_dzn.so`, a Linux ICD in the Debian WSL
//! guest; this binary is a Windows PE and loads a Windows `.dll` through
//! `vulkan-1.dll`. So the renderer's GPU path is two steps — it writes the
//! triangles, and `probes/nvbridge_fill.c` draws them in the guest — and asking
//! this process to submit is refused as `gpu-in-process-unsupported` rather than
//! attempted.

use crate::geom::Point;
use crate::swf::Refusal;

/// The component name the devkit's stack record uses.
pub const COMPONENT: &str = "nvbridge";

/// The join's name in the devkit's stack record, kept verbatim.
pub const JOIN: &str = "Shokado SPIR-V -> nvbridge renderer";

/// The receipt a GPU run writes, relative to the project's root.
pub const RECEIPT: &str = "reports/shokado-nvbridge.json";

/// One string field of a JSON object, without a JSON parser.
///
/// The receipt is small and this crate has a writer, not a reader. A field that
/// is absent returns `None`, and the caller refuses by name: a default here
/// would be a claim that no run wrote.
fn field<'a>(text: &'a str, key: &str) -> Option<&'a str> {
    let needle = format!("\"{key}\"");
    let at = text.find(&needle)?;
    let rest = &text[at + needle.len()..];
    let colon = rest.find(':')?;
    let value = rest[colon + 1..].trim_start();
    if let Some(stripped) = value.strip_prefix('"') {
        let end = stripped.find('"')?;
        return Some(&stripped[..end]);
    }
    let end = value.find([',', '\n', '}'])?;
    Some(value[..end].trim())
}

/// What a GPU run measured, with the digest of the bytes it is read from.
#[derive(Clone, Debug)]
pub struct Measured {
    pub path: &'static str,
    pub digest: String,
    pub outcome: String,
    pub rendered: bool,
    pub submitted: bool,
    pub readback: String,
    pub vertices: usize,
    pub adapter: String,
    pub host: String,
}

/// Read the GPU run's receipt, or refuse by name.
pub fn measured() -> Result<Measured, Refusal> {
    let text = std::fs::read_to_string(RECEIPT).map_err(|error| {
        Refusal::new(
            "gpu-receipt-absent",
            format!(
                "{RECEIPT}: {error}; the cell rasterizer is the frame's path until a run writes it"
            ),
        )
    })?;
    let outcome = field(&text, "outcome")
        .ok_or_else(|| Refusal::new("gpu-receipt-field-absent", format!("{RECEIPT}: no outcome")))?
        .to_string();
    let rendered = field(&text, "rendered") == Some("true");
    let submitted = field(&text, "submitted") == Some("true");
    let readback = field(&text, "readback")
        .ok_or_else(|| Refusal::new("gpu-receipt-field-absent", format!("{RECEIPT}: no readback")))?
        .to_string();
    let vertices = field(&text, "recorded_vertices")
        .and_then(|value| value.parse::<usize>().ok())
        .ok_or_else(|| {
            Refusal::new("gpu-receipt-field-absent", format!("{RECEIPT}: no recorded vertex count"))
        })?;
    Ok(Measured {
        path: RECEIPT,
        digest: crate::sha256::receipt_bytes(text.as_bytes()),
        outcome,
        rendered,
        submitted,
        readback,
        vertices,
        adapter: field(&text, "adapter").unwrap_or("unnamed").to_string(),
        host: field(&text, "host").unwrap_or("unnamed").to_string(),
    })
}

/// The state a receipt records, as one of the two names the devkit uses.
/// The join's state, with the read-back as its own result.
///
/// Three results, not two: a draw that ran and a frame that cannot be read back
/// is not "joined" (no frame was produced) and is not "NOT JOINED" (the draw did
/// run on the physical GPU). The devkit's two names had no third, and the wider
/// one is what buffy recorded as `shokado-join-understated`.
pub fn state_name(measured: &Result<Measured, Refusal>) -> &'static str {
    match measured {
        Ok(measured) if measured.submitted && measured.readback == "held" => "joined",
        Ok(measured) if measured.submitted => "joined-for-draw",
        Ok(_) => "NOT JOINED",
        Err(_) => "not measured",
    }
}

/// A triangle list, which is what a Vulkan pipeline takes.
#[derive(Clone, Debug, Default)]
pub struct DrawCommand {
    pub vertices: Vec<Point>,
    pub indices: Vec<u32>,
    pub rgba: [u8; 4],
}

/// What a submitted command list would have painted.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Submitted {
    pub commands: usize,
    pub triangles: usize,
}

/// Hand a command list to the path from this process.
///
/// It refuses by name rather than returning an empty frame, because an empty
/// frame and a frame nobody could draw look the same to a caller.
pub fn submit(commands: &[DrawCommand]) -> Result<Submitted, Refusal> {
    Err(Refusal::new(
        "gpu-in-process-unsupported",
        format!(
            "{}: the measured driver is libvulkan_dzn.so inside the Debian WSL guest and this binary \
             is a Windows PE; {} triangles in {} command(s) go through probes/nvbridge_fill.c instead",
            COMPONENT,
            commands.iter().map(|command| command.indices.len() / 3).sum::<usize>(),
            commands.len()
        ),
    ))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_missing_receipt_is_not_measured_rather_than_not_joined() {
        let missing: Result<Measured, Refusal> = Err(Refusal::new("gpu-receipt-absent", ""));
        assert_eq!(state_name(&missing), "not measured");
    }
}
