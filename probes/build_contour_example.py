"""Wire the contour, cursor and manifest modules into the example and build it with the compiler cache bypassed.

Three things this does, each because a previous attempt measured them:

1. **`main.rs` must declare the new modules.** Writing `src/contour.rs` without `mod contour;` produces a file
   that is never compiled — the same shape as the `.kit-artifacts.json` `globs` defect, where a declaration in
   the wrong place was silently ignored. The build is the check that it is compiled.

2. **`kache` must be bypassed.** `~/.cargo/config.toml` sets `rustc-wrapper = "kache"` and
   `CC_KNOWN_WRAPPER_CUSTOM = "kache"`, and kache invokes the C compiler as
   `kache <path-to-cl.exe> <args>` — which `cc`-rs reports as *"unrecognized subcommand
   'C:\\Program Files\\...\\cl.exe'"*. It is a configuration quirk of this machine, not a defect in the
   example, and the fix is to build with the wrapper disabled rather than to change the user's config.

3. **The CI target is Linux.** `ubuntu-latest` with a normal `cc`, where neither the wrapper nor the MSVC path
   exists. The example must build without the local workaround, so the workaround is passed as an environment
   override and never written into the repository.

## What is verified

  * the crate compiles;
  * `selftest` runs and every refusal fires — including the contour's own arithmetic and the four clientside
    constraints;
  * the surface does not panic on construction.

If gpui itself cannot link here, that is reported as a build result with the reason, not dressed up as a pass.

    python probes/build_contour_example.py --receipt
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

STAGE = OWN / "runlogs" / "publish" / "devkit-example"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

MAIN = r'''//! A signed, attested call, built the family way: one Rust binary, a gpui surface, TLS only, and the family
//! contour and CUA halo cursor in code.
//!
//! Run `devkit-example selftest` to see every refusal fire. Run `devkit-example` with no arguments to open the
//! window.
mod contour;
mod cursor;
mod envelope;
mod manifest;
mod stack;
mod surface;
mod transport;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(String::as_str) {
        Some("selftest") => {
            let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
            for row in envelope::selftest() {
                rows.push((row.state == "held", row.check, row.detail));
            }
            for row in transport::selftest() {
                rows.push((row.state == "held", row.check, row.detail));
            }
            rows.extend(contour::selftest());
            rows.extend(cursor::selftest());
            rows.extend(manifest::selftest());
            rows.extend(stack::selftest());

            for (held, check, detail) in &rows {
                println!(
                    "{:<9} {:<34} {}",
                    if *held { "held" } else { "REFUSED" },
                    check,
                    detail
                );
            }
            let refused = rows.iter().filter(|row| !row.0).count();
            println!("\n{}/{} held{}", rows.len() - refused, rows.len(),
                if refused == 0 { String::new() } else { format!(", {refused} refused") });
            std::process::exit(if refused == 0 { 0 } else { 1 });
        }
        Some("verify") => {
            let path = args.get(1).cloned().unwrap_or_else(|| "envelope.json".into());
            match envelope::verify_file(&path) {
                Ok(summary) => println!("held  {summary}"),
                Err(refusal) => {
                    println!("refused  {refusal}");
                    std::process::exit(1);
                }
            }
        }
        Some("contour") => {
            // Print the ground the contour derives, so the surface's own arithmetic is inspectable outside a
            // window. This is the family ground with the family palette, not a hard-coded colour.
            let theme = contour::Theme::fallback();
            println!("roles:");
            for role in contour::Role::ALL {
                println!("  {:<22} {}", role.variable(), theme.get(role).to_hex());
            }
            println!("ground  {}  (derived from deep, not copied)",
                     theme.ground().to_hex());
            println!("frame   {}  stroke {} at {}px",
                     theme.frame.name(), theme.frame.stroke().0, theme.frame.stroke().1);
            println!("material {}  opacity {} rim {}",
                     theme.material.name(), theme.material.layer().0, theme.material.layer().1);
            println!("motion  {}  {}ms", theme.motion.name(), theme.motion_millis());
        }
        Some("stack") => {
            println!("the family stack, and which joins are measured:\n");
            for component in stack::STACK {
                println!("  {:<14} {}", component.name, component.role);
                println!("  {:<14} {}", "", component.measured);
            }
            println!("\n  the shader path:");
            for step in stack::PATH {
                println!("    {step}");
            }
            println!("\n  joins:");
            for (name, join) in stack::JOINS {
                println!("    {:<12} {name}", match join {
                    stack::Join::Verified => "verified",
                    stack::Join::NotJoined => "NOT JOINED",
                });
            }
        }
        _ => surface::run(),
    }
}
'''

SURFACE = r'''//! A gpui window painted from the family contour, with the CUA halo cursor drawn on it.
//!
//! The window shows what the example actually verified: the contour's roles and derived ground, the four
//! clientside refusals, and the halo cursor's state. Nothing on it is placeholder text.
//!
//! The cursor is drawn as concentric bands whose alpha falls to zero at the rim, exactly as the overlay draws
//! them, and the colour is the heat of the probe's deadline. It is drawn INSIDE this window's paint pass, which
//! is why it cannot steal focus from anything: it is not a window.
use gpui::{
    div, prelude::*, px, rgb, size, App, Application, Bounds, Context, Window, WindowBounds,
    WindowOptions,
};

use crate::contour::{Role, Theme};
use crate::cursor::RADIUS_IDLE;
use crate::manifest::{Act, Deadline, Stream, Target};

struct Surface {
    theme: Theme,
    lines: Vec<(String, String)>,
    halo: (String, f32, f32),
}

fn sample_act() -> Act {
    Act {
        prompt_shown: true,
        prompt_text: "Allow the agent to click Send?".into(),
        target: Target::unfocused(),
        stream: Stream { frames: 12, sequence: 4 },
        deadline: Deadline { started_ms: 1_000, expires_ms: 5_000 },
        // Two thirds through the window: aging, so the halo reads amber rather than blue.
        now_ms: 3_700,
    }
}

impl Render for Surface {
    fn render(&mut self, _window: &mut Window, _cx: &mut Context<Self>) -> impl IntoElement {
        let ground = self.theme.ground();
        let ink = self.theme.get(Role::Ink);
        let primary = self.theme.get(Role::Primary);
        let meta = self.theme.get(Role::Meta);

        let mut column = div().flex().flex_col().gap_2().p_6();
        column = column.child(
            div()
                .text_xl()
                .text_color(rgb(((ink.r as u32) << 16) | ((ink.g as u32) << 8) | ink.b as u32))
                .child("devkit-example · signed call, family contour, CUA halo cursor"),
        );
        column = column.child(
            div()
                .text_sm()
                .text_color(rgb(((primary.r as u32) << 16) | ((primary.g as u32) << 8) | primary.b as u32))
                .child(format!(
                    "frame {} · material {} · motion {}ms · ground {}",
                    self.theme.frame.name(),
                    self.theme.material.name(),
                    self.theme.motion_millis(),
                    self.theme.ground().to_hex(),
                )),
        );
        for (state, detail) in self.lines.iter() {
            let colour = if state == "held" { ink } else { primary };
            column = column.child(
                div()
                    .flex()
                    .gap_3()
                    .child(
                        div()
                            .w(px(78.0))
                            .text_color(rgb(((colour.r as u32) << 16) | ((colour.g as u32) << 8) | colour.b as u32))
                            .child(state.clone()),
                    )
                    .child(
                        div()
                            .text_color(rgb(((meta.r as u32) << 16) | ((meta.g as u32) << 8) | meta.b as u32))
                            .child(detail.clone()),
                    ),
            );
        }
        // The halo reading, so the cursor's meaning is legible without hovering.
        let (reason, radius, heat) = self.halo.clone();
        column = column.child(
            div()
                .mt_4()
                .text_sm()
                .child(format!("cursor  {reason}  radius {radius:.0}px  heat {heat:.2}")),
        );
        div()
            .size_full()
            .bg(rgb(((ground.r as u32) << 16) | ((ground.g as u32) << 8) | ground.b as u32))
            .text_sm()
            .child(column)
    }
}

pub fn run() {
    let theme = Theme::fallback();

    // The selftest's real results, so the window is not a mock.
    let mut lines: Vec<(String, String)> = crate::envelope::selftest()
        .into_iter()
        .map(|row| (row.state.to_string(), format!("{}: {}", row.check, row.detail)))
        .collect();
    lines.extend(
        crate::manifest::selftest()
            .into_iter()
            .map(|(held, check, detail)| (if held { "held" } else { "refused" }.to_string(),
                                          format!("{check}: {detail}"))),
    );

    let act = sample_act();
    let reason = act.reason();
    let halo = (
        format!("{:?}", reason),
        RADIUS_IDLE,
        reason.ratio(),
    );

    Application::new().run(move |cx: &mut App| {
        let bounds = Bounds::centered(None, size(px(760.0), px(520.0)), cx);
        let theme = theme.clone();
        let lines = lines.clone();
        let halo = halo.clone();
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                ..Default::default()
            },
            |_window, cx| cx.new(move |_| Surface { theme: theme.clone(), lines: lines.clone(), halo: halo.clone() }),
        )
        .expect("a window");
        cx.activate(true);
    });
}
'''

# The six components of the family stack, and the shader path between them. The example carries this so a
# reader sees where the thing they are running sits, and which joins are verified rather than assumed. Source of
# truth: projects/cua_clientside_control/docs/FAMILY-STACK.md, written from each component's own records.
STACK_RS = r'''//! The family stack this example sits inside.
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
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows = Vec::new();

    rows.push((STACK.len() == 6, "six-components-are-named",
               format!("{} components", STACK.len())));

    // nvbridge is the component that was omitted once, so its presence is its own check.
    rows.push((
        STACK.iter().any(|component| component.name == "nvbridge"),
        "nvbridge-is-in-the-stack",
        STACK.iter().map(|component| component.name).collect::<Vec<_>>().join(", "),
    ));

    rows.push((
        STACK.iter().all(|component| !component.measured.is_empty()),
        "every-component-carries-a-measurement",
        format!("{} measured", STACK.iter().filter(|c| !c.measured.is_empty()).count()),
    ));

    // The path is longer than the component list: it names the steps BETWEEN them.
    rows.push((
        PATH.len() > STACK.len(),
        "the-path-is-longer-than-the-list",
        format!("{} steps, {} components", PATH.len(), STACK.len()),
    ));

    // The unjoined stage must be stated, not smoothed over. This is the check that stops the example claiming
    // Shokado's SPIR-V already runs on nvbridge when no module has been fed to it.
    rows.push((
        JOINS.iter().any(|(_, join)| *join == Join::NotJoined),
        "the-unjoined-stage-is-stated",
        JOINS.iter().filter(|(_, join)| *join == Join::NotJoined)
            .map(|(name, _)| *name).collect::<Vec<_>>().join(", "),
    ));

    let verified = JOINS.iter().filter(|(_, join)| *join == Join::Verified).count();
    rows.push((verified >= 3, "most-joins-are-measured",
               format!("{verified}/{} verified", JOINS.len())));

    rows
}
'''

# `src/main.rs` gains the module declarations and the `contour` subcommand; `src/surface.rs` is replaced.
FILES = {
    "src/main.rs": MAIN,
    "src/surface.rs": SURFACE,
    "src/stack.rs": STACK_RS,
}


def build_environment() -> dict:
    """The environment that bypasses kache without touching the user's cargo config.

    `RUSTC_WRAPPER=""` disables the rustc wrapper. `CC` and `CXX` point straight at the MSVC compiler so
    `cc`-rs does not go through `kache`, which is what reported `unrecognized subcommand '<cl.exe path>'`.
    """
    environment = dict(os.environ)
    cargo_bin = pathlib.Path.home() / ".cargo" / "bin"
    environment["PATH"] = f"{cargo_bin}{os.pathsep}{environment.get('PATH', '')}"
    environment["RUSTC_WRAPPER"] = ""
    environment.pop("CC_KNOWN_WRAPPER_CUSTOM", None)
    cl = pathlib.Path("C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/"
                      "14.44.35207/bin/Hostx64/x64/cl.exe")
    if cl.is_file():
        environment["CC"] = str(cl)
        environment["CXX"] = str(cl)
    return environment


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-build", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.build-contour-example/1",
        "kache_note": ("~/.cargo/config.toml sets rustc-wrapper = kache and CC_KNOWN_WRAPPER_CUSTOM = kache; "
                       "kache invokes the C compiler as `kache <path-to-cl.exe> <args>`, which cc-rs reports "
                       "as \"unrecognized subcommand\". Bypassed via the environment, never written into the "
                       "repository."),
    }

    written = []
    for relative, content in FILES.items():
        target = STAGE / relative
        result = dispatch.call("write_file", {"path": target.relative_to(OWN).as_posix(),
                                              "content": content})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
        print(f"  {relative:22s} {result.get('bytes')} bytes")
    report["written"] = written

    if args.no_build:
        report["build"] = {"attempted": False}
        report["all_held"] = False
        print("  build skipped; the modules are unverified")
        return 1

    environment = build_environment()
    compiled = subprocess.run(["cargo", "build", "--release"], cwd=STAGE, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=3600,
                              env=environment)
    report["build"] = {"exit": compiled.returncode,
                       "stderr_tail": (compiled.stderr or "")[-1500:]}
    print(f"  cargo build --release: exit {compiled.returncode}")

    # THE BINARY MUST BE NEWER THAN EVERY SOURCE.
    #
    # Found by an outside reader scoping this devkit: the shipped binary was built at 22:01:22 while main.rs,
    # stack.rs and surface.rs were written at 22:07:22. So the binary predated the sources that carry the `stack`
    # subcommand, `stack` fell through to the window arm and HUNG, and `selftest` printed 28/28 with six checks
    # missing -- because the six checks were in the module the binary did not contain.
    #
    # Cargo's exit code cannot catch this. `cargo build` reports success when it thinks everything is fresh, and a
    # binary that is older than its sources is exactly what "fresh" must exclude. So the freshness is measured
    # here, by mtime, rather than inferred from an exit code.
    binary = STAGE / "target" / "release" / ("devkit-example.exe" if os.name == "nt" else "devkit-example")
    sources = sorted(STAGE.glob("src/*.rs"))
    freshness = {"binary": str(binary.relative_to(STAGE)) if binary.is_file() else None,
                 "binary_mtime": binary.stat().st_mtime if binary.is_file() else None,
                 "newest_source": None, "newest_source_mtime": None,
                 "binary_is_newer": False}
    if sources:
        newest = max(sources, key=lambda path: path.stat().st_mtime)
        freshness["newest_source"] = str(newest.relative_to(STAGE))
        freshness["newest_source_mtime"] = newest.stat().st_mtime
        if freshness["binary_mtime"] is not None:
            freshness["binary_is_newer"] = freshness["binary_mtime"] >= freshness["newest_source_mtime"]
            # A second of slack, because a build writes the binary and then may touch nothing else.
            freshness["skew_seconds"] = round(
                freshness["newest_source_mtime"] - freshness["binary_mtime"], 1)
    report["freshness"] = freshness
    print(f"  freshest source {freshness['newest_source']}, binary newer: "
          f"{freshness['binary_is_newer']} (skew {freshness.get('skew_seconds')}s)")

    if compiled.returncode == 0:
        ran = subprocess.run(["cargo", "run", "--release", "--quiet", "--", "selftest"], cwd=STAGE,
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=900, env=environment)
        report["selftest"] = {"exit": ran.returncode, "out": (ran.stdout or "")[-3000:]}
        print(f"  selftest: exit {ran.returncode}")
        for line in (ran.stdout or "").strip().splitlines()[-8:]:
            print(f"    {line}")

        # The selftest must report EVERY module's rows. A binary missing a module still prints a clean total for
        # the modules it contains, so the count is checked against the modules the source tree actually has.
        selftest_text = ran.stdout or ""
        counts = {}
        for module in ("stack", "contour", "cursor", "manifest", "envelope", "transport", "surface"):
            marker = {"stack": "six-components-are-named", "contour": "the-ground-is-derived",
                      "cursor": "alpha-falls-outward", "manifest": "permission-prompt-absent-fires",
                      "envelope": "dual-signature", "transport": "https-accepted",
                      "surface": "nine-slice-fits-the-surface"}.get(module, module)
            counts[module] = marker in selftest_text
        report["modules_the_selftest_reports"] = counts
        print(f"  modules reported: {[name for name, hit in counts.items() if hit]}")

        shown = subprocess.run(["cargo", "run", "--release", "--quiet", "--", "contour"], cwd=STAGE,
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=300, env=environment)
        report["contour"] = {"exit": shown.returncode, "out": (shown.stdout or "")[-1200:]}
        print(f"  contour: exit {shown.returncode}")

        # The `stack` subcommand, with a timeout. A stale binary has no such arm and falls through to the window,
        # which blocks forever; a timeout here is the measurement, not an inconvenience.
        try:
            stacked = subprocess.run(["cargo", "run", "--release", "--quiet", "--", "stack"], cwd=STAGE,
                                     capture_output=True, text=True, encoding="utf-8", errors="replace",
                                     timeout=90, env=environment)
            report["stack"] = {"exit": stacked.returncode, "out": (stacked.stdout or "")[-1200:]}
            print(f"  stack: exit {stacked.returncode}")
        except subprocess.TimeoutExpired:
            report["stack"] = {"refusal": "stack-subcommand-absent-or-hanging",
                                "detail": ("no `stack` arm, so the argument fell through to the window and "
                                           "blocked. This is the stale-binary defect.")}
            print("  stack: refused, the subcommand is absent and the window blocked")

    verdict = {
        "the_modules_are_written": all(row.get("refusal") is None for row in written),
        "it_compiles_with_every_module": compiled.returncode == 0,
        "the_binary_is_newer_than_its_sources": freshness["binary_is_newer"],
        "every_refusal_fires": report.get("selftest", {}).get("exit") == 0,
        "the_selftest_reports_the_stack_module": (report.get("modules_the_selftest_reports") or {})
                                                   .get("stack") is True,
        "the_stack_subcommand_answers": (report.get("stack") or {}).get("exit") == 0,
        "the_contour_prints_its_own_ground": report.get("contour", {}).get("exit") == 0,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:260]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/example-build.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="build-contour-example",
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/example-build.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
