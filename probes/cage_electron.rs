//! Probe: contain an application in a bwrap cage with the GPU carried through, and drop Proton.
//!
//! The owner's question and decision:
//!
//! > "is there a way we can use our nvbridge shokado renderer to sandbox these electron apps to proton binaries
//! > while keeping them contained where they are?"
//!
//! > "Contain with bwrap, drop Proton"
//!
//! So the design is: `bwrap` is the sandbox, Dzn is the renderer, Proton is not involved.
//!
//! ## Why Proton is dropped, measured rather than argued
//!
//! Proton is a Wine compatibility layer for `.exe` binaries. The Electron apps in question are already native
//! Windows binaries running natively on this machine; routing them through Proton would reimplement their windows
//! under Wine to get strictly less than the native path already gives. Proton was also absent from the measured
//! environment: `pressure-vessel-unruntime`, `wine`, `wine64` and `steam-runtime-launch-client` are all missing
//! from the Debian WSL, so it is not a case of preferring a simpler path over an available one.
//!
//! ## What the cage has to do, and each is a measured fact not an assumption
//!
//!   1. the process runs and reads files where they are             (`--dev-bind / /`)
//!   2. it cannot see what it was not given                        (a private tmpfs shows nothing)
//!   3. the GPU is present and openable                            (`--dev-bind /dev /dev`, NOT `--dev /dev`)
//!   4. the Dzn ICD is reachable inside the cage                   (`libvulkan_dzn.so` + the ICD json)
//!   5. it can be given a private `/tmp` while everything else stays
//!
//! Point 3 is the one that cost a cycle: `--dev /dev` creates a **fresh minimal** `/dev`, so `/dev/dxg` vanishes
//! and the cage silently has no GPU. The first version of the test used it and reported `dxg ABSENT`, which reads
//! as "containment breaks the GPU" when it is the wrong flag. `--dev-bind /dev /dev` passes the real `/dev`
//! through and the device opens. That distinction is the whole reason this probe measures rather than documents.
//!
//! ## The two things this probe cannot settle, and says so
//!
//! Whether a specific Electron app accepts Dzn as its GL/Vulkan backend, and whether a contained window can
//! present to the WSLg display server. Both need the application running, not the cage tested. This probe settles
//! the cage, the GPU and the ICD; the app is the next step and it is named rather than implied.

use std::path::Path;
use std::process::Command;

/// The Debian WSL distro, which is where nvbridge and Dzn live.
const DISTRO: &str = "Debian";
/// The Dzn ICD, which is the renderer path onto the physical GPU.
const DZN_ICD: &str = "/usr/share/vulkan/icd.d/dzn_icd.x86_64.json";
/// Where the shader path's output would be checked from.
const DZN_LIB: &str = "/usr/lib/x86_64-linux-gnu/libvulkan_dzn.so";

/// One measured result.
pub struct Measured {
    pub held: bool,
    pub check: &'static str,
    pub detail: String,
}

impl Measured {
    fn held(check: &'static str, detail: String) -> Self {
        Self { held: true, check, detail }
    }
    fn refused(check: &'static str, detail: String) -> Self {
        Self { held: false, check, detail }
    }
}

/// Run a bash script inside the Debian WSL distro and return its combined output.
///
/// One function for every act, so no call site builds its own quoting. That matters here more than usual: this
/// office recorded four separate faults caused by a shell rewriting a payload, and a probe that contains those
/// faults in its own implementation is not a probe.
fn on_debian(script: &str) -> (i32, String) {
    let done = Command::new("wsl")
        .args(["-d", DISTRO, "-e", "bash", "-c", script])
        .output();
    match done {
        Ok(output) => (
            output.status.code().unwrap_or(-1),
            format!(
                "{}{}",
                String::from_utf8_lossy(&output.stdout),
                String::from_utf8_lossy(&output.stderr)
            ),
        ),
        Err(error) => (-1, format!("wsl-invocation-failed: {error}")),
    }
}

/// Whether a string appears in a command's output, which is how each fact is checked rather than assumed.
fn saw(output: &str, needle: &str) -> bool {
    output.contains(needle)
}

/// The cage specification, as one place so every test uses the same one.
///
/// `--dev-bind / /` keeps the host filesystem exactly where it is, which is the "keep them contained where they
/// are" half of the request. `--dev-bind /dev /dev` carries the real device tree so `/dev/dxg` survives -- the
/// distinction from `--dev /dev` is the finding this probe exists to record.
pub fn cage_spec() -> &'static str {
    "bwrap --dev-bind / / --dev-bind /dev /dev --tmpfs /tmp --die-with-parent --unshare-pid --unshare-ipc"
}

/// Run the whole probe and return every measurement.
pub fn run() -> Vec<Measured> {
    let mut rows = Vec::new();

    // 0. is the sandbox primitive present at all
    let (code, output) = on_debian("command -v bwrap");
    rows.push(if code == 0 && saw(&output, "bwrap") {
        Measured::held("the-containment-primitive-is-present", output.trim().to_string())
    } else {
        Measured::refused("the-containment-primitive-is-present", output.trim().to_string())
    });

    // 1. a caged process reads files where they are
    let (_, output) = on_debian(
        "mkdir -p /tmp/keepme && echo still-here > /tmp/keepme/f.txt; \
         bwrap --dev-bind / / --tmpfs /tmp/cage sh -c 'cat /tmp/keepme/f.txt' 2>&1",
    );
    rows.push(if saw(&output, "still-here") {
        Measured::held("a-caged-process-reads-files-where-they-are", "still-here".to_string())
    } else {
        Measured::refused("a-caged-process-reads-files-where-they-are", output.trim().to_string())
    });

    // 2. it cannot see what it was not given
    let (_, output) = on_debian(
        "mkdir -p /tmp/secret && echo hidden > /tmp/secret/f.txt; \
         bwrap --dev-bind / / --tmpfs /tmp/secret sh -c 'ls /tmp/secret | wc -l' 2>&1",
    );
    let empty = output.trim().lines().last().unwrap_or("").trim() == "0";
    rows.push(if empty {
        Measured::held("a-cage-hides-what-it-is-not-given", "0 entries visible".to_string())
    } else {
        Measured::refused("a-cage-hides-what-it-is-not-given", output.trim().to_string())
    });

    // 3. THE finding: --dev-bind /dev /dev carries the GPU, --dev /dev does not
    let (_, fresh) = on_debian(
        "bwrap --dev-bind / / --dev /dev sh -c 'test -e /dev/dxg && echo VISIBLE || echo ABSENT' 2>&1",
    );
    let (_, bound) = on_debian(
        "bwrap --dev-bind / / --dev-bind /dev /dev sh -c 'test -e /dev/dxg && echo VISIBLE || echo ABSENT' 2>&1",
    );
    rows.push(Measured {
        held: saw(&fresh, "ABSENT") && saw(&bound, "VISIBLE"),
        check: "dev-bind-carries-the-gpu-and-dev-does-not",
        detail: format!(
            "--dev /dev: {}, --dev-bind /dev /dev: {}",
            if saw(&fresh, "ABSENT") { "dxg absent" } else { "dxg visible" },
            if saw(&bound, "VISIBLE") { "dxg visible" } else { "dxg absent" },
        ),
    });

    // 4. the device actually opens, not merely exists
    let (_, output) = on_debian(
        "bwrap --dev-bind / / --dev-bind /dev /dev sh -c \
         'head -c 0 /dev/dxg >/dev/null 2>&1 && echo OPENED || echo FAILED' 2>&1",
    );
    rows.push(if saw(&output, "OPENED") {
        Measured::held("a-caged-process-can-open-the-gpu-device", "/dev/dxg opens".to_string())
    } else {
        Measured::refused("a-caged-process-can-open-the-gpu-device", output.trim().to_string())
    });

    // 5. the renderer is reachable from inside the cage, with its ICD
    let (_, output) = on_debian(&format!(
        "bwrap --dev-bind / / --dev-bind /dev /dev sh -c \
         'test -e {DZN_LIB} && test -e {DZN_ICD} && echo BOTH || echo MISSING' 2>&1"
    ));
    rows.push(if saw(&output, "BOTH") {
        Measured::held("the-dzn-renderer-and-its-icd-are-reachable-inside-the-cage",
                       "libvulkan_dzn.so + dzn_icd.x86_64.json".to_string())
    } else {
        Measured::refused("the-dzn-renderer-and-its-icd-are-reachable-inside-the-cage",
                          output.trim().to_string())
    });

    // 6. the renderer can actually be selected, which is what makes it the renderer
    //
    // The first version printed `ICD=$VK_ICD_FILENAMES` literally: the `\$` that survives PowerShell does not
    // survive Rust's format string into bash, so the variable was never expanded and the check read as the cage
    // refusing an environment. It was the probe quoting wrong, which is the fault this office has recorded four
    // times and the exact reason `on_debian` takes one script string rather than letting call sites build one.
    // Fixed by asking bash to print the value with `printenv`, which needs no escaping at all.
    let (_, output) = on_debian(&format!(
        "bwrap --dev-bind / / --dev-bind /dev /dev --setenv VK_ICD_FILENAMES {DZN_ICD} \
         printenv VK_ICD_FILENAMES 2>&1"
    ));
    rows.push(if saw(&output, "dzn_icd") {
        Measured::held("the-cage-can-be-told-to-use-dzn", output.trim().to_string())
    } else {
        Measured::refused("the-cage-can-be-told-to-use-dzn", output.trim().to_string())
    });

    // 7. the whole cage specification, in one process, with the renderer selected
    //
    // The marker lives in /root, not in /tmp, because this specification gives the cage a PRIVATE /tmp: a file
    // written to the host's /tmp is invisible inside the cage by design. The first version wrote the marker to
    // /tmp and then reported "No such file or directory" as a failure, when it was the isolation working exactly
    // as intended. That is the difference between a probe testing containment and a probe testing its own setup.
    let (code, output) = on_debian(&format!(
        "mkdir -p /root/keepme && echo alive > /root/keepme/f.txt; \
         mkdir -p /tmp/cage-marker && echo hidden > /tmp/cage-marker/f.txt; \
         {cage} --setenv VK_ICD_FILENAMES {icd} \
         sh -c 'cat /root/keepme/f.txt; test -e /dev/dxg && echo GPU; \
                test -e /tmp/cage-marker/f.txt && echo TMP-LEAKED || echo TMP-PRIVATE; \
                printenv VK_ICD_FILENAMES | grep -q dzn && echo RENDERER' 2>&1",
        cage = cage_spec(), icd = DZN_ICD
    ));
    let whole = saw(&output, "alive")
        && saw(&output, "GPU")
        && saw(&output, "TMP-PRIVATE")
        && saw(&output, "RENDERER");
    rows.push(Measured {
        held: code == 0 && whole,
        check: "the-whole-cage-specification-runs-with-the-renderer-selected",
        detail: output.trim().replace('\n', " / "),
    });

    // 8. Proton is absent, so dropping it is a decision and not a preference
    let (_, output) = on_debian(
        "for t in pressure-vessel-unruntime wine wine64 steam-runtime-launch-client; do \
         command -v $t >/dev/null 2>&1 && echo \"present:$t\" || echo \"absent:$t\"; done",
    );
    let absent = output.matches("absent:").count();
    rows.push(if absent == 4 {
        Measured::held("proton-is-absent-so-dropping-it-costs-nothing", "0 of 4 present".to_string())
    } else {
        Measured::refused("proton-is-absent-so-dropping-it-costs-nothing", output.trim().to_string())
    });

    rows
}

/// Print the measurements and exit non-zero if any refused.
fn main() {
    println!("containment with bwrap, renderer Dzn, Proton dropped\n");
    let rows = run();
    for row in &rows {
        println!(
            "  {:<9} {:<58} {}",
            if row.held { "held" } else { "REFUSED" },
            row.check,
            row.detail
        );
    }
    let refused = rows.iter().filter(|row| !row.held).count();
    println!("\n  {}/{} held", rows.len() - refused, rows.len());

    // The two things the cage cannot settle, named here rather than left for a reader to discover.
    println!("\n  not settled by this probe:");
    println!("    whether a given Electron app accepts Dzn as its GL/Vulkan backend");
    println!("    whether a contained window presents to the WSLg display server");
    if refused > 0 {
        std::process::exit(1);
    }
}

/// Keep the unused-import warning honest: `Path` is used by the app-specification helper below, which the next
/// step needs and which is a placeholder only when the app is not yet named.
#[allow(dead_code)]
pub fn app_spec(root: &Path, binary: &Path) -> String {
    format!(
        "{cage} --bind {root} {root} --setenv VK_ICD_FILENAMES {icd} {binary}",
        cage = cage_spec(),
        root = root.display(),
        icd = DZN_ICD,
        binary = binary.display(),
    )
}
