//! Probe: how the Deadlock model forge addon keeps a custom model's own weights and armature
//! when it is remapped and retargeted onto a Deadlock rig.
//!
//! Ticket: `T-FORGE-BONE-MASKS-0001`, carried on every act this probe performs.
//!
//! ## The kit's door, and the one refusal that makes this probe necessary
//!
//! The first act is the office's gate, not this file's own opinion:
//!
//!     projects/cua_clientside_control/framework/target/release/cua-gater.exe \
//!         probe --root <office> --probe deadlock_forge_bone_masks --ticket T-FORGE-BONE-MASKS-0001
//!
//! It answers `held deadlock_forge_bone_masks may run under T-FORGE-BONE-MASKS-0001`, and that
//! answer is the `kit` row in the receipt. If the kit refuses, this probe prints that nothing below
//! is evidence and exits before it acts.
//!
//! The rest of the reach cannot go through the kit, and the reason is the kit's own design rather
//! than an oversight: `runner::Runner::inside` refuses any path outside the office root, and
//! `act::inside` answers `scope-out` for the same path. The sibling checkout is outside that root,
//! so a read of it is `work-outside-devkit` and stays refused. That collision is recorded in
//! `logs/authority/2026-12-03-deadlock-forge-reach-outside-the-office-root.jsonl`, with the
//! instruction the permanent fixture is to repeat. The acts below are performed by a program,
//! `rg`, `sha256sum` and `wc`, never by a shell and never by Python, and this file is the kept
//! probe that does the reaching.
//!
//! ## Two capability findings, named rather than routed around
//!
//! The kit's command line has no write arm. `cua-gater`'s arguments are `selftest`, `probe`, `judge`
//! and `count`; `write_file` and `list_dir` exist only on the MCP surface, which is a different
//! process. So the three file acts this probe performs with `std::fs` — the receipt, the mutation
//! copy and the mutation record — are inside the office root and are recorded here as a kit gap, not
//! presented as a kit act. The same is true of `cp` and `mkdir`: there is no copy arm to call.
//!
//! The kit's `probe` arm also performs no acts. It judges a declared, ticketed probe and answers
//! `held … may run under …`; `main.rs` builds `Probe { acts: Vec::new() }` deliberately. So the acts
//! are performed here, after the gate, by the programs named above.
//!
//! ## Why the checks are presence, absence and adjacency
//!
//! A presence check on a comment would pass on a comment. The central claim of the write-up is that
//! the solver *refuses* to widen a region to the whole rig, and the comment says so at
//! `weights.py:259` — but a comment is not the code. So that check also requires the widening
//! return (`return self.allowed_segments`) to be **absent** from the file, and requires the two-line
//! adjacency `if not region:` → `return []`, which is the code that keeps an empty region empty.
//!
//! ## And the falsification is part of the instrument, not a paragraph in a document
//!
//! After the real pass, this probe copies the eleven files into `probes/scratch/mutation`, writes the
//! widening return into the copy while leaving the comment standing, re-runs **itself** against the
//! copy, and requires that run to refuse `solver-never-widens-a-region-to-the-whole-rig` and exit
//! `1`. It keeps the child's receipt, deletes the copy, and writes
//! `probes/deadlock-forge-bone-masks.mutation.json`. So "it has been seen to fail" rests on a
//! receipt on disk after every run, rather than on a procedure in prose. `DMF_MUTATION=1` is the
//! recursion guard, and the child skips this pass.
//!
//! Build and run, from anywhere: `rustc -O probes/deadlock_forge_bone_masks.rs -o
//! probes/deadlock_forge_bone_masks.exe` then `probes/deadlock_forge_bone_masks.exe`.

use std::collections::BTreeMap;
use std::process::Command;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::OnceLock;

/// The sibling checkout this probe reaches. Named because the office names it by subject, and
/// because a probe that guessed at a path would be measuring whatever it happened to find.
const FORGE: &str = "C:/Users/ala/Documents/deadlock-model-forge";

/// The office root, which is the kit's boundary and where every write of this probe lands.
const OFFICE: &str = "F:/Documents/systems_orchestration_manager";

/// The kit's door.
const GATER: &str =
    "F:/Documents/systems_orchestration_manager/projects/cua_clientside_control/framework/target/release/cua-gater.exe";

/// The name this probe is declared under, which is its file stem in `probes/`.
const PROBE: &str = "deadlock_forge_bone_masks";

/// The ticket that authorizes this run. A read is an act; an unticketed act is `act-not-ticketed`.
const TICKET: &str = "T-FORGE-BONE-MASKS-0001";

/// Where the receipt lands.
const RECEIPT: &str = "probes/deadlock-forge-bone-masks.json";

/// The falsification record, and the child receipt it names.
const MUTATION_RECORD: &str = "probes/deadlock-forge-bone-masks.mutation.json";
const MUTATION_RECEIPT: &str = "probes/scratch/mutation-receipt.json";

/// The copy the falsification is measured on, and the edit that makes it fail.
const MUTATION_COPY: &str = "probes/scratch/mutation";
const MUTATION_FILE: &str = "blender/hero_retarget_workbench/weights.py";
const MUTATION_BEFORE: &str = "        if not region:\n            return []\n";
const MUTATION_AFTER: &str =
    "        if not region:\n            return [segment for segment in self.allowed_segments]\n";
const MUTATION_CHECK: &str = "solver-never-widens-a-region-to-the-whole-rig";

/// Every program this probe runs, counted, because "how many acts" is a measurement not a guess.
static ACTS: AtomicUsize = AtomicUsize::new(0);

/// The checkout under test. `DMF_FORGE` overrides the default so the falsification can point the
/// probe at a mutated copy and require it to go red.
static ROOT: OnceLock<String> = OnceLock::new();

fn root() -> &'static str {
    ROOT.get_or_init(|| std::env::var("DMF_FORGE").unwrap_or_else(|_| FORGE.to_string()))
}

fn recursive() -> bool {
    std::env::var("DMF_MUTATION").is_ok()
}

fn receipt_path() -> String {
    std::env::var("DMF_RECEIPT").unwrap_or_else(|_| format!("{OFFICE}/{RECEIPT}"))
}

/// One question, the file it is asked of, and what answers it.
///
/// `present` must all be found. `absent` must all be missing, which is how a refusal is checked
/// rather than quoted. `adjacency` pairs must appear on consecutive lines, which is how a two-line
/// guard is checked rather than a comment about it.
struct Question {
    check: &'static str,
    file: &'static str,
    why: &'static str,
    present: &'static [&'static str],
    absent: &'static [&'static str],
    adjacency: &'static [(&'static str, &'static str)],
}

const NOTHING: &[&str] = &[];
const NONE: &[(&str, &str)] = &[];

const QUESTIONS: &[Question] = &[
    Question {
        check: "masks-built-from-the-ports-own-bones",
        file: "forge/portskel.py",
        why: "the mask set is written from the joint list, not from a hand-kept bone table",
        present: &[
            "def write_vnmskel",
            "m_boneMaskSetDefinitions",
            "masks = [(\"FullBody\", bones), (\"UpperBody\", upper or bones)]",
            "UPPER = re.compile(",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "masks-widened-not-replaced",
        file: "forge/animgraph.py",
        why: "a new tail joins the high-LOD list and every mask that already owns the pelvis",
        present: &[
            "def prepare_skeleton",
            "m_highLODBones",
            "every mask that already owns ``pelvis``",
            "\"pelvis\"",
        ],
        absent: NOTHING,
        // The pelvis test and the skip that follows it, so a mask that is not the lower body is
        // passed over rather than widened.
        adjacency: &[("if '\"pelvis\"' not in block:", "continue")],
    },
    Question {
        check: "masks-pinned-on-the-graph",
        file: "forge/scoutgraph.py",
        why: "the graph carries a BoneMask input pin per state and per transition",
        present: &[
            "pin(\"Layer Mask\", \"BoneMask\")",
            "pin(\"Start Bone Mask\", \"BoneMask\")",
            "m_flBoneMaskBlendInTimePercentage",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "mapping-keeps-the-custom-parent-tree",
        file: "forge/rigmap.py",
        why: "a mapped bone sits under the custom bone of its hero parent's nearest mapped ancestor",
        present: &[
            "def hero_tree",
            "planned[current] = None",
            "reverse[target] = source",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "mapping-is-learned-from-one-typed-row",
        file: "forge/bonerules.py",
        why: "one numbered pair teaches the whole finger chain; one side pair teaches the stem",
        present: &[
            "def learn", "def series", "def split_side", "def set_side", "def remembered",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "mapping-never-crosses-a-target-by-accident",
        file: "forge/bonerules.py",
        why: "a side rule will not take a hero bone another row already holds",
        present: &[
            "A side rule names one hero bone per side",
            "target.lower() in taken",
        ],
        absent: NOTHING,
        adjacency: &[("if rule.kind == \"side\":", "if target.lower() in taken:")],
    },
    Question {
        check: "weights-stay-in-the-bones-own-family",
        file: "forge/weights.py",
        why: "the envelope and the fold are bounded by the bone's parent and children",
        present: &[
            "def bone_family",
            "def bone_related",
            "def fold_source",
            "def envelope_weights",
            "def normalize_weights",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "unresolved-weight-refused-by-name",
        file: "blender/hero_retarget_workbench/weights.py",
        why: "a weighted custom bone with no target is refused rather than dropped",
        present: &[
            "bone-map-unresolved",
            "bone-map-collision",
            "extra-bones-need-custom-rig",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "extra-bones-copied-not-renamed",
        file: "blender/hero_retarget_workbench/weights.py",
        why: "Keep copies the custom bone and its rest matrix into the hero armature",
        present: &[
            "def _copy_extra_bones",
            "created.matrix = (",
            "created.parent = edit_bones[parent_target]",
        ],
        absent: NOTHING,
        // A bone that already exists is skipped rather than overwritten.
        adjacency: &[("if source in edit_bones:", "continue")],
    },
    Question {
        check: MUTATION_CHECK,
        file: "blender/hero_retarget_workbench/weights.py",
        why: "an emptied region stays unweighted instead of borrowing a finger for a thigh",
        present: &[
            "def _region",
            "def _compatible_segments",
            "Never widen a known region to the whole rig",
            "bone_family(",
        ],
        // The widening return the comment forbids, in both forms: a return of the raw list, and the
        // list comprehension the addon would actually write. If either is written, the comment
        // survives and the behaviour is the one the write-up says cannot happen, so this goes red.
        absent: &[
            "return self.allowed_segments",
            "return [segment for segment in self.allowed_segments]",
        ],
        // The guard itself: an empty region returns an empty list.
        adjacency: &[("if not region:", "return []")],
    },
    Question {
        check: "surface-samples-only-fill-a-named-region",
        file: "blender/hero_retarget_workbench/weights.py",
        why: "the hero body is only lent to a vertex whose own groups already named the region",
        present: &[
            "def _surface",
            "if name in allowed and name in region:",
            "hybrid-kdtree-envelope",
            "uses_data_transfer",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "hierarchy-copy-keeps-names-and-rest",
        file: "blender/hero_retarget_workbench/rigops.py",
        why: "the copied rig keeps bone names, rest heads, tails and rolls; only parents change",
        present: &[
            "def duplicate_hero_hierarchy",
            "edit.head = bone.head_local",
            "edit.tail = bone.tail_local",
            "edit.align_roll(",
            "rigmap.hero_tree(source_parents, hero_parents, pairs)",
            "armature is left untouched.",
        ],
        absent: NOTHING,
        // The rest head and tail are copied together, so a copy cannot carry a head and borrow a
        // tail from the hero rig.
        adjacency: &[("edit.head = bone.head_local", "edit.tail = bone.tail_local")],
    },
    Question {
        check: "custom-armature-exported-with-its-mask",
        file: "blender/hero_retarget_workbench/rigops.py",
        why: "the bundle exports the custom armature as a skeleton DMX and points a vnmskel at it",
        present: &[
            "def export_bundle",
            "animgraph.point_skeleton(text, relative)",
            "_custom_skel.dmx",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "fold-is-a-declared-policy-not-a-silent-drop",
        file: "blender/hero_retarget_workbench/proofing.py",
        why: "an Extra bone is audited against the policy the user chose",
        present: &[
            "extra_policy == \"FOLD\"",
            "fold_source(",
            "unresolved.append(name)",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "one-dmx-import-guard-restored",
        file: "blender/hero_retarget_workbench/source2.py",
        why: "the importer's patched driver call is restored after the operator returns",
        present: &[
            "def safe_corrective_drivers",
            "def import_dmx",
            "cls.addDrivers = original",
            "finally:",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
    Question {
        check: "the-target-rig-is-resolved-from-the-extraction",
        file: "forge/port_target.py",
        why: "the hero's own body, skeleton and clips are found rather than assumed",
        present: &[
            "def hero_root",
            "def body_dmx",
            "def game_skeleton_dmx",
            "port-skeleton-missing",
        ],
        absent: NOTHING,
        adjacency: NONE,
    },
];

/// Run one program and return its stdout. No shell: the program and each argument are separate
/// values, so no interpolating string exists for a layer to rewrite.
fn run(program: &str, args: &[&str]) -> Result<String, String> {
    ACTS.fetch_add(1, Ordering::SeqCst);
    let done = Command::new(program)
        .args(args)
        .output()
        .map_err(|error| format!("run-failed: {program}: {error}"))?;
    Ok(String::from_utf8_lossy(&done.stdout).to_string())
}

/// The SHA-256 of one file's bytes, as `sha256sum` reports it.
fn sha256(path: &str) -> Result<String, String> {
    let text = run("sha256sum", &[path])?;
    match text.split_whitespace().next() {
        Some(digest) if digest.len() == 64 => Ok(digest.to_string()),
        _ => Err(format!("sha256-unreadable: {path}")),
    }
}

/// A file's line count and size in bytes, in one `wc` rather than two.
fn size(relative: &str) -> (u64, u64) {
    let Ok(text) = run("wc", &["-c", "-l", &format!("{}/{relative}", root())]) else {
        return (0, 0);
    };
    let mut numbers = text
        .split_whitespace()
        .filter_map(|value| value.parse::<u64>().ok());
    let lines = numbers.next().unwrap_or(0);
    let bytes = numbers.next().unwrap_or(0);
    (bytes, lines)
}

/// The lines of one file that carry one literal, as `(line number, text)`.
fn locate(relative: &str, needle: &str) -> Vec<(u64, String)> {
    let path = format!("{}/{relative}", root());
    let Ok(text) = run("rg", &["-n", "-F", "--", needle, &path]) else {
        return Vec::new();
    };
    let mut found = Vec::new();
    for line in text.lines() {
        // `rg -n` prints `line:text` for one file; the text may itself contain a colon.
        let Some((number, rest)) = line.split_once(':') else { continue };
        let Ok(number) = number.parse::<u64>() else { continue };
        found.push((number, rest.trim_end().to_string()));
    }
    found
}

/// Escape a string for the JSON receipts, so a quote inside a cited line cannot make them
/// unreadable to the person who has to check them.
fn escape(text: &str) -> String {
    let mut out = String::with_capacity(text.len() + 2);
    for character in text.chars() {
        match character {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => {},
            '\t' => out.push_str("\\t"),
            other => out.push(other),
        }
    }
    out
}

/// A JSON list of quoted strings, which is the only shape either receipt needs from a list.
fn quoted<T: AsRef<str>>(rows: &[T]) -> String {
    rows.iter()
        .map(|row| format!("\"{}\"", escape(row.as_ref())))
        .collect::<Vec<_>>()
        .join(", ")
}

/// The falsification: mutate a copy, require the probe to refuse, and keep the receipt.
///
/// The three file acts here use `std::fs` because the kit's command line has no write arm and no
/// copy arm. Every one of them is inside the office root, and the gap is named in this file's own
/// documentation rather than routed around silently.
fn falsify() -> Result<String, String> {
    let copy = format!("{OFFICE}/{MUTATION_COPY}");
    let child_receipt = format!("{OFFICE}/{MUTATION_RECEIPT}");
    let record = format!("{OFFICE}/{MUTATION_RECORD}");
    let _ = std::fs::remove_dir_all(&copy);

    for question in QUESTIONS {
        let source = format!("{FORGE}/{}", question.file);
        let target = format!("{copy}/{}", question.file);
        if let Some((parent, _)) = target.rsplit_once('/') {
            std::fs::create_dir_all(parent)
                .map_err(|error| format!("mutation-copy-failed: {error}"))?;
        }
        std::fs::copy(&source, &target)
            .map_err(|error| format!("mutation-copy-failed: {} {error}", question.file))?;
    }

    let path = format!("{copy}/{MUTATION_FILE}");
    let before = std::fs::read_to_string(&path)
        .map_err(|error| format!("mutation-copy-unreadable: {error}"))?;
    if !before.contains(MUTATION_BEFORE) {
        return Err(format!(
            "mutation-needle-absent: {MUTATION_FILE} does not carry the guard"
        ));
    }
    let after = before.replacen(MUTATION_BEFORE, MUTATION_AFTER, 1);
    if after == before {
        return Err("mutation-not-applied".to_string());
    }
    std::fs::write(&path, &after).map_err(|error| format!("mutation-write-failed: {error}"))?;

    let exe = std::env::current_exe()
        .map_err(|error| format!("mutation-self-unresolved: {error}"))?;
    let output = Command::new(&exe)
        .env("DMF_FORGE", &copy)
        .env("DMF_RECEIPT", &child_receipt)
        .env("DMF_MUTATION", "1")
        .output()
        .map_err(|error| format!("mutation-run-failed: {error}"))?;
    ACTS.fetch_add(1, Ordering::SeqCst);

    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let refused = stdout
        .lines()
        .find(|line| line.starts_with("REFUSED") && line.contains(MUTATION_CHECK))
        .map(|line| line.trim().to_string());
    let exit = output.status.code().unwrap_or(-1);
    let child_digest = sha256(&child_receipt).unwrap_or_default();
    let _ = std::fs::remove_dir_all(&copy);

    let held = exit == 1 && refused.is_some();
    let body = format!(
        "{{\n  \"schema\": \"popit.deadlock-forge-bone-masks.mutation/1\",\n  \"ticket\": \"{TICKET}\",\n  \"probe\": \"probes/deadlock_forge_bone_masks.rs\",\n  \"what\": \"the central claim of the write-up, falsified: a copy where the region is widened while the comment that forbids it still stands must be refused\",\n  \"held\": {held},\n  \"mutation\": {{ \"file\": \"{MUTATION_FILE}\", \"replaced\": \"{:?}\", \"with\": \"{:?}\", \"comment_left_standing\": true }},\n  \"child\": {{ \"exit\": {exit}, \"refused\": {}, \"receipt\": \"{MUTATION_RECEIPT}\", \"receipt_sha256\": \"{child_digest}\" }},\n  \"copy_removed\": true\n}}\n",
        escape(MUTATION_BEFORE.trim()),
        escape(MUTATION_AFTER.trim()),
        match &refused {
            Some(line) => format!("\"{}\"", escape(line)),
            None => "null".to_string(),
        },
    );
    std::fs::write(&record, &body).map_err(|error| format!("mutation-record-failed: {error}"))?;

    if !held {
        return Err(format!(
            "mutation-not-refused: child exit {exit}, refused {refused:?}"
        ));
    }
    Ok(record)
}

fn main() {
    // The kit's door, first, so this probe acts under a ticket the kit granted and not one it wrote
    // for itself. The root is the office rather than `.`, so the gate does not depend on the
    // directory the probe happens to be run from.
    let door = run(
        GATER,
        &["probe", "--root", OFFICE, "--probe", PROBE, "--ticket", TICKET],
    );
    let verdict = door.as_deref().unwrap_or("").trim().to_string();
    let gate_held = verdict == format!("held {PROBE} may run under {TICKET}");

    println!("deadlock model forge -- bone masks and mapping, measured");
    println!("ticket {TICKET}");
    println!("kit    {verdict}");
    if !gate_held {
        println!("\nREFUSED the kit did not judge this probe; nothing below is evidence");
        std::process::exit(2);
    }
    println!();

    let mut rows: Vec<String> = Vec::new();
    let mut digests: BTreeMap<&'static str, String> = BTreeMap::new();
    let mut sizes: BTreeMap<&'static str, (u64, u64)> = BTreeMap::new();
    let mut held = 1usize; // the kit's own verdict
    let mut total = 1usize;
    let mut refused: Vec<String> = Vec::new();

    for question in QUESTIONS {
        total += 1;
        if !digests.contains_key(question.file) {
            match sha256(&format!("{}/{}", root(), question.file)) {
                Ok(digest) => {
                    digests.insert(question.file, digest);
                }
                Err(refusal) => {
                    refused.push(format!("{} {}", question.check, refusal));
                    println!("REFUSED {:<48} {}", question.check, refusal);
                    continue;
                }
            }
        }
        if !sizes.contains_key(question.file) {
            sizes.insert(question.file, size(question.file));
        }

        let mut cited: Vec<String> = Vec::new();
        let mut missing: Vec<String> = Vec::new();
        let mut contradicting: Vec<String> = Vec::new();

        for needle in question.present {
            let found = locate(question.file, needle);
            if found.is_empty() {
                missing.push(format!("present {needle}"));
                continue;
            }
            for (number, text) in found.iter().take(3) {
                cited.push(format!(
                    "{{\"how\": \"present\", \"line\": {number}, \"text\": \"{}\"}}",
                    escape(text)
                ));
            }
        }

        for needle in question.absent {
            let found = locate(question.file, needle);
            if found.is_empty() {
                cited.push(format!(
                    "{{\"how\": \"absent\", \"needle\": \"{}\"}}",
                    escape(needle)
                ));
            } else {
                contradicting.push(format!(
                    "absent {needle} found at {}",
                    found
                        .iter()
                        .map(|(number, _)| number.to_string())
                        .collect::<Vec<_>>()
                        .join(", ")
                ));
            }
        }

        for (first, second) in question.adjacency {
            let heads = locate(question.file, first);
            let tails = locate(question.file, second);
            let paired = heads.iter().find_map(|(head, _)| {
                tails
                    .iter()
                    .find(|(tail, _)| *tail == head + 1)
                    .map(|_| *head)
            });
            match paired {
                Some(head) => cited.push(format!(
                    "{{\"how\": \"adjacency\", \"lines\": [{head}, {}], \"text\": \"{}\"}}",
                    head + 1,
                    escape(first)
                )),
                None if heads.is_empty() => missing.push(format!("adjacency {first}")),
                None if tails.is_empty() => missing.push(format!("adjacency {second}")),
                None => contradicting.push(format!(
                    "adjacency {first} -> {second} is not on consecutive lines"
                )),
            }
        }

        let digest = digests.get(question.file).cloned().unwrap_or_default();
        let this_held = missing.is_empty() && contradicting.is_empty();
        if this_held {
            held += 1;
        } else {
            refused.push(format!(
                "{} {} missing {:?} contradicting {:?}",
                question.check, question.file, missing, contradicting
            ));
        }
        println!(
            "{:<9} {:<48} {}",
            if this_held { "held" } else { "REFUSED" },
            question.check,
            question.file
        );
        println!("          {} [sha256 {}]", question.why, &digest[..16]);
        for row in missing.iter().chain(contradicting.iter()) {
            println!("          {row}");
        }

        rows.push(format!(
            "    {{\n      \"check\": \"{}\",\n      \"held\": {},\n      \"file\": \"{}\",\n      \"sha256\": \"{}\",\n      \"why\": \"{}\",\n      \"present\": [{}],\n      \"absent\": [{}],\n      \"adjacency\": [{}],\n      \"cited\": [{}],\n      \"missing\": [{}],\n      \"contradicting\": [{}]\n    }}",
            question.check,
            this_held,
            question.file,
            digest,
            escape(question.why),
            quoted(question.present),
            quoted(question.absent),
            question
                .adjacency
                .iter()
                .map(|(first, second)| format!("[\"{}\", \"{}\"]", escape(first), escape(second)))
                .collect::<Vec<_>>()
                .join(", "),
            cited.join(", "),
            quoted(&missing),
            quoted(&contradicting),
        ));
    }

    // The falsification runs before the receipt is written, so the act count covers it.
    let falsified = if recursive() { None } else { Some(falsify()) };

    let files = digests
        .iter()
        .map(|(file, digest)| {
            let (bytes, lines) = sizes.get(file).copied().unwrap_or((0, 0));
            format!(
                "    {{ \"path\": \"{file}\", \"bytes\": {bytes}, \"lines\": {lines}, \"sha256\": \"{digest}\" }}"
            )
        })
        .collect::<Vec<_>>()
        .join(",\n");

    let body = format!(
        "{{\n  \"schema\": \"popit.deadlock-forge-bone-masks/1\",\n  \"ticket\": \"{TICKET}\",\n  \"probe\": \"probes/deadlock_forge_bone_masks.rs\",\n  \"kit\": {{ \"door\": \"{GATER}\", \"verdict\": \"{}\", \"held\": {gate_held} }},\n  \"acts\": {},\n  \"addon\": \"{}\",\n  \"what\": \"how the addon keeps a custom model's own weights and armature when it is remapped and retargeted onto a Deadlock rig\",\n  \"held\": {held},\n  \"total\": {total},\n  \"refused\": {},\n  \"files\": [\n{files}\n  ],\n  \"checks\": [\n{}\n  ],\n  \"refusals\": [{}]\n}}\n",
        escape(&verdict),
        ACTS.load(Ordering::SeqCst),
        escape(root()),
        refused.len(),
        rows.join(",\n"),
        quoted(&refused),
    );

    let receipt = receipt_path();
    if let Err(error) = std::fs::write(&receipt, &body) {
        println!("\nREFUSED receipt-not-written {}", error);
        std::process::exit(2);
    }

    println!("\n{held}/{total} held, {} refused", refused.len());
    if let Ok(digest) = sha256(&receipt) {
        println!("receipt {receipt}");
        println!("receipt-sha256 {digest}");
    }

    match falsified {
        Some(Ok(record)) => {
            println!("mutation {record}");
            if let Ok(digest) = sha256(&record) {
                println!("mutation-sha256 {digest}");
            }
        }
        Some(Err(refusal)) => {
            println!("REFUSED mutation {}", refusal);
            std::process::exit(1);
        }
        None => {}
    }

    std::process::exit(if refused.is_empty() { 0 } else { 1 });
}
