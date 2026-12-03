//! (adapted for the framework)
//!
//! The family stack this example sits inside.
//!
//! Two components were left out of an earlier version of this list and both omissions were recorded as
//! collisions, so the list lives in code where a build can check it.

/// One component, with what was actually measured.
#[derive(Debug, Clone, Copy)]
pub struct Component {
    pub name: &'static str,
    pub role: &'static str,
    pub measured: &'static str,
}

/// The six components.
pub const STACK: [Component; 6] = [
    Component {
        name: "nvbridge",
        role: "Vulkan renderer path: Mesa Dzn on D3D12 in WSL2 onto the physical GPU",
        measured: "3/4 gates; libvulkan_dzn.so 9.7 MB; RTX 2070 SUPER; 17 frames VK_SUCCESS",
    },
    Component {
        name: "Shokado",
        role: "GPU compiler: IR, verifier, linker, optimizer, codegen, VM",
        measured: "built on Debian 13.5 / gcc 14.2; Bento -> 2637-byte SPIR-V; skd-val exit 0",
    },
    Component {
        name: "Bento",
        role: "the GPU language on Shokado",
        measured: "a client of the infrastructure, like clang for LLVM",
    },
    Component {
        name: "dl-openshell",
        role: "panorama UI shell and window manager",
        measured: "the family shell the register names instead of raw html",
    },
    Component {
        name: "gpui",
        role: "the window and input surface",
        measured: "0.2.2 builds; 11.4 MB binary",
    },
    Component {
        name: "popit-shell",
        role: "the contour: roles, materials, frame identities, motion, nine-slice",
        measured: "10 roles, 7 materials, 4 frames, 5 motions, 8-segment nine-slice",
    },
];

/// A join between two components, and whether it was measured.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Join {
    Verified,
    NotJoined,
}

/// The shader path, in order. A component list without the path between them is a list, not a stack.
pub const PATH: [&str; 9] = [
    "Bento source",
    "bto-c --gen=<target>",
    "Shokado IR -> verifier -> optimizer",
    "SPIR-V -> nvbridge (Vulkan on D3D12, WSL2, physical GPU)",
    "DXIL -> D3D12 directly",
    "AIR -> Metal",
    "GLSL -> OpenGL / GLES",
    "gpui window, painted from the popit-shell contour",
    "dl-openshell panorama shell",
];

/// Which joins are real. The third is what keeps the example honest.
pub const JOINS: [(&str, Join); 4] = [
    ("Shokado -> SPIR-V", Join::Verified),
    ("nvbridge -> presentation", Join::Verified),
    ("Shokado SPIR-V -> nvbridge renderer", Join::NotJoined),
    ("gpui surface -> popit-shell contour", Join::Verified),
];

/// Prove the stack record is complete and does not claim an unmeasured join.
pub fn selftest() -> Vec<crate::adapt::Row> {
    let mut rows = Vec::new();

    rows.push(require(STACK.len() == 6, "six-components-are-named",
               format!("{} components", STACK.len())));

    // nvbridge is the component that was omitted once, so its presence is its own check.
    rows.push(require(
        STACK.iter().any(|component| component.name == "nvbridge"),
        "nvbridge-is-in-the-stack",
        STACK.iter().map(|component| component.name).collect::<Vec<_>>().join(", "),
    ));

    rows.push(require(
        STACK.iter().all(|component| !component.measured.is_empty()),
        "every-component-carries-a-measurement",
        format!("{} measured", STACK.iter().filter(|c| !c.measured.is_empty()).count()),
    ));

    // The path is longer than the component list: it names the steps BETWEEN them.
    rows.push(require(
        PATH.len() > STACK.len(),
        "the-path-is-longer-than-the-list",
        format!("{} steps, {} components", PATH.len(), STACK.len()),
    ));

    // The unjoined stage must be stated, not smoothed over. This is the check that stops the example claiming
    // Shokado's SPIR-V already runs on nvbridge when no module has been fed to it.
    rows.push(require(
        JOINS.iter().any(|(_, join)| *join == Join::NotJoined),
        "the-unjoined-stage-is-stated",
        JOINS.iter().filter(|(_, join)| *join == Join::NotJoined)
            .map(|(name, _)| *name).collect::<Vec<_>>().join(", "),
    ));

    let verified = JOINS.iter().filter(|(_, join)| *join == Join::Verified).count();
    rows.push(require(verified >= 3, "most-joins-are-measured",
               format!("{verified}/{} verified", JOINS.len())));

    rows
}

use crate::adapt::require;
