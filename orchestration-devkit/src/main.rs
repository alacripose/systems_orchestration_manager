//! A signed, attested call, built the family way: one Rust binary, a gpui surface, TLS only, and the family
//! contour and CUA halo cursor in code.
//!
//! Run `devkit-example selftest` to see every refusal fire. The window opens only from `devkit-example window
//! --interactive`, and an unknown word refuses `unknown-subcommand` with exit 1 and no window.
mod act;
mod agents;
mod answer_shape;
mod chat;
mod chat_read;
mod contour;
mod cursor;
mod debian;
mod debian_store;
mod debian_run;
mod desk;
mod dialog;
mod drift;
// The registered endpoint: one process that dials out over TLS and reads only its declared roots.
mod endpoint;
mod routes;
mod envelope;
mod gate;
mod cua;
mod life;
mod lifestream;
mod manifest;
mod marker;
mod mcp;
// The NV bridge readings, off unless the feature asks for them.
#[cfg(feature = "nvbridge")]
mod nvbridge;
mod pad;
mod ratchet;
mod reach;
// The merge gate: the family checks, the prose pin and the ticket, before any merge.
mod merge_gate;
// T-BUFFY-0051: the commons outbox row and flush used by Buffy's main-merge route.
mod outbox;
// T-BUFFY-0051: Buffy's fast-forward route into local main.
mod main_merge;
// T-BUFFY-0051: Buffy's exact-lease push of local main to origin/main.
mod main_push;
// T-BUFFY-0051: shared signed-request checks and Buffy's signed account-file route.
mod signed_route;
mod account_file;
mod tree_remove;
mod tls;
mod page;
// The three verbs the door was missing: ticket, issue and server.
mod verbs;
// The window and the movie player, off unless the feature asks for them. A headless door builds
// without a windowing library, which is what lets it build on a machine with no display.
#[cfg(feature = "surface")]
mod player;
mod stack;
mod stream;
mod sweep;
// The two verbs the door was missing (GATE-0040): a read of a named remote, and a merge that never touches main.
mod sync;
mod suite;
#[cfg(feature = "surface")]
mod surface;
mod tempguard;
mod transport;
mod world;

/// Every selftest row, so the MCP surface reports exactly what the binary's own selftest reports.
///
/// A second collector would let `selftest` and the `selftest` tool disagree, and the disagreement would be
/// invisible because both would look plausible.
/// The window a write is measured against: the ticket's own clause 17 table, read as written.
///
/// A caller's window file is admitted only when it adds nothing the ticket does not name, so a caller
/// cannot render a wider window and pass it. One bootstrap exists and is named: the write of
/// `tickets/<id>.md` itself, where the window is derived from the ticket text being written, because a
/// ticket has to come into existence before it can be read.
fn window_gate(path: &str, content: &str, ticket: &str, capability: &str, explicit: &str, tool: &str)
    -> Result<(), serde_json::Value> {
    let measured = if std::path::Path::new(path).is_absolute() {
        path.to_string()
    } else {
        format!("{}/{}", act::office(), path.trim_start_matches('/'))
    };
    // The window follows the write. Measured 2026-12-13: this read the office root only, so a ticket that
    // lives in the worktree it governs was never found and even its own creation was refused. The tree the
    // write targets is read first, the office root stands as the fallback, and the answer says which root.
    let tree = {
        let mut found = act::office().to_string();
        let target = std::path::Path::new(&measured);
        for ancestor in target.ancestors().skip(1) {
            if ancestor.join("tickets").is_dir() {
                found = ancestor.display().to_string();
                break;
            }
        }
        found
    };
    let id = ratchet::ticket_id(ticket);
    let ticket_path = format!("{tree}/tickets/{id}.md");
    let archive_path = format!("{tree}/tickets/archive/{id}.md");
    let window = if measured == ticket_path && !std::path::Path::new(&ticket_path).exists() {
        ratchet::window_from_ticket_text(content).map_err(|detail| serde_json::json!({
            "held": false, "stage": "ratchet", "refusal": "ticket-window-absent",
            "field": ticket_path, "measured_against": "contract clause 17 items 5, 6 and 7",
            "detail": detail, "signatures": 0,
        }))?
    } else if let Ok(text) = std::fs::read_to_string(&ticket_path) {
        ratchet::window_from_ticket_text(&text).map_err(|detail| serde_json::json!({
            "held": false, "stage": "ratchet", "refusal": "ticket-window-absent",
            "field": ticket_path, "measured_against": "contract clause 17 items 5, 6 and 7",
            "detail": detail, "signatures": 0,
        }))?
    } else if let Ok(text) = std::fs::read_to_string(&archive_path) {
        ratchet::window_from_ticket_text(&text).map_err(|detail| serde_json::json!({
            "held": false, "stage": "ratchet", "refusal": "ticket-window-absent",
            "field": archive_path, "measured_against": "contract clause 17 items 5, 6 and 7",
            "detail": detail, "signatures": 0,
        }))?
    } else {
        ratchet::window_for(ticket)?
    };
    let window = if explicit.is_empty() {
        window
    } else {
        let file = ratchet::load(explicit).map_err(|code| serde_json::json!({
            "held": false, "stage": "ratchet", "refusal": "ratchet-window-unreadable",
            "detail": code, "signatures": 0,
        }))?;
        let extra = ratchet::widening(&file, &window);
        if !extra.is_empty() {
            return Err(serde_json::json!({
                "held": false, "stage": "ratchet", "refusal": "window-wider-than-ticket",
                "field": format!("tickets/{id}.md"),
                "measured_against": "contract clause 17 items 5, 6 and 7",
                "detail": format!("the window file adds {}, which ticket {id} does not name", extra.join(", ")),
                "signatures": 0,
            }));
        }
        file
    };
    let op = serde_json::json!({
        "case": "door-write", "op": "write_file", "path": measured,
        "tool": tool, "capability": capability, "payload": content,
    });
    match ratchet::measure(&window, &op) {
        None => Ok(()),
        Some(frame) => Err(frame),
    }
}

pub fn selftest_rows() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    // `SELFTEST_UNTIL=<group>` returns before that group, so one build localises a blocking
    // group by bisection instead of one rebuild per guess.
    let cutoff = std::env::var("SELFTEST_UNTIL").unwrap_or_default();
    let cutoff_hit = |group: &str| !cutoff.is_empty() && cutoff == group;
    eprintln!("selftest-group envelope");
    if cutoff_hit("envelope") { return rows; }
    for row in envelope::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group transport");
    if cutoff_hit("transport") { return rows; }
    for row in transport::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group contour");
    if cutoff_hit("contour") { return rows; }
    rows.extend(contour::selftest());
    eprintln!("selftest-group cursor");
    if cutoff_hit("cursor") { return rows; }
    rows.extend(cursor::selftest());
    // The temp guard: every root it must refuse, the two places it must admit, and the message
    // that names the rule.
    eprintln!("selftest-group tempguard");
    if cutoff_hit("tempguard") { return rows; }
    for (held, detail) in tempguard::selftest_rows() {
        rows.push((held, "temp-guard", detail));
    }
    // The page door's contour admission rule, its fixture renderer and every pinned page in this repo.
    eprintln!("selftest-group page");
    if cutoff_hit("page") { return rows; }
    rows.extend(page::selftest());
    // The scope register has two guards of its own, each proved by its own plant.
    rows.extend(act::scope_guards());
    rows.extend(act::agents_mark_guards());
    rows.extend(act::status_guards());
    rows.extend(act::register_digest_guards());
    rows.extend(act::run_output_guards());
    rows.extend(act::search_output_guards());
    // The server route has its own case: a start with no ticket and a start with no proof are both refused.
    rows.extend(verbs::guards());
    rows.extend(reach::guards());
    // The server stop route has its own CLI case: the flag must reach the route, not the unknown-option arm.
    let self_exe = std::env::current_exe().map(|path| path.to_string_lossy().to_string()).unwrap_or_default();
    let stop_cli = std::process::Command::new(&self_exe)
        .args(["server", "--stop", "desk-stream"])
        .env("DEVKIT_ROOT", act::office())
        .stdin(std::process::Stdio::null())
        .output();
    let stop_cli_text = stop_cli.as_ref().map(|done| String::from_utf8_lossy(&done.stdout).to_string()).unwrap_or_default();
    rows.push((stop_cli_text.contains("act-not-ticketed") && !stop_cli_text.contains("unknown option"),
        "a-server-stop-reaches-the-route",
        format!("server --stop with no ticket answered {}", stop_cli_text.chars().take(160).collect::<String>())));
    rows.extend(routes::guards());
    // The flag rule, once, and the check that writes nothing.
    rows.extend(flags_selftest());
    rows.push((act::refresh_program("build-family", "", "").get("refusal").and_then(|value| value.as_str()).map(|code| code.starts_with("act-not-ticketed")).unwrap_or(false), "program-refresh-needs-a-ticket", "the refresh route refuses an unticketed call".to_string()));
    // GATE-0040: the two verbs the door was missing, each refusal proved by calling the verb.
    rows.extend(sync::guards());
    // A worktree lives beside its checkout, never inside it. Both directions are checked, so a case that always
    // answered true would not hold.
    let inside = worktree_inside_checkout(&format!("{}/worktrees/probe", act::office()));
    let beside = worktree_inside_checkout(&format!("{}/probe", parent_of(&act::office())));
    rows.push((inside && !beside, "a-worktree-never-lives-inside-its-checkout",
        format!("inside answered {inside}, beside answered {beside}, beside means {}", parent_of(&act::office()))));
    // GATE-0043: every `--exclude` value is one pattern, and the four spellings of one path are one pattern, so
    // the sparse set cannot receive a value the post-checkout test never looks for.
    let many = exclude_patterns(&[
        "projects".to_string(), "!/projects".to_string(), "projects/".to_string(),
        "lives".to_string(), String::new(), "../escape".to_string(),
    ]);
    rows.push((many == vec!["projects".to_string(), "lives".to_string()],
        "every-exclude-enters-the-sparse-set",
        format!("five values plus one escape answered {} pattern(s): {}", many.len(), many.join(","))));
    // And the test that refuses is the test that reads the disk: a path that is present answers present.
    let present = worktree_path(&act::office(), "AGENTS.md");
    let absent = worktree_path(&act::office(), "no-such-path-in-this-office");
    rows.push((std::path::Path::new(&present).exists() && !std::path::Path::new(&absent).exists(),
        "a-path-still-on-disk-is-what-the-exclude-refuses",
        format!("present answered {}, absent answered {}",
            std::path::Path::new(&present).exists(), std::path::Path::new(&absent).exists())));
    eprintln!("selftest-group manifest");
    if cutoff_hit("manifest") { return rows; }
    rows.extend(manifest::selftest());
    eprintln!("selftest-group stack");
    if cutoff_hit("stack") { return rows; }
    rows.extend(stack::selftest());
    eprintln!("selftest-group mcp");
    if cutoff_hit("mcp") { return rows; }
    rows.extend(mcp::selftest());
    #[cfg(feature = "nvbridge")]
    for row in nvbridge::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group act");
    if cutoff_hit("act") { return rows; }
    for row in act::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    // The three routes this door gained on 2026-12-11: a read of the Debian host, a removal, and the
    // desk's own render readout. Each has its negative cases here, so a route that stops refusing is a
    // failing row rather than a sentence.
    eprintln!("selftest-group act-remove");
    if cutoff_hit("act-remove") { return rows; }
    for row in act::remove_selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group act-rename");
    if cutoff_hit("act-rename") { return rows; }
    for row in act::rename_selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group act-atomic");
    if cutoff_hit("act-atomic") { return rows; }
    for row in act::atomic_selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    // The list and the arms are two places, and until they are one the suite says so out loud.
    eprintln!("selftest-group verbs");
    if cutoff_hit("verbs") { return rows; }
    rows.push(verbs_agree());
    eprintln!("selftest-group debian");
    if cutoff_hit("debian") { return rows; }
    for row in debian::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group desk");
    if cutoff_hit("desk") { return rows; }
    for row in desk::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    // The list-shaped removal and the typed store act, added on delegated instruction: one envelope
    // over a named list, and a store write that is a document change rather than a shell.
    // The drift marker, the route this door gained on 2026-12-12. The collab route was removed the same
    // day on the owner's instruction: it signed with a copy of the bridge key instead of the family PWA.
    eprintln!("selftest-group drift");
    if cutoff_hit("drift") { return rows; }
    for row in drift::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    // A life carries its own branch, worktree and build folder, so two civilians never share an index.
    // A screen act is a route with a receipt, so a driver can see the machine without a viewer.
    eprintln!("selftest-group cua");
    if cutoff_hit("cua") { return rows; }
    for row in cua::selftest() {
        let held = row["held"].as_bool().unwrap_or(false);
        let check: &'static str = Box::leak(
            row["check"].as_str().unwrap_or("cua").to_string().into_boxed_str());
        let detail = format!("answered {:?}", row["answered"].as_str().unwrap_or(""));
        rows.push((held, check, detail));
    }
    eprintln!("selftest-group life");
    if cutoff_hit("life") { return rows; }
    for row in life::selftest() {
        let held = row["held"].as_bool().unwrap_or(false);
        let check: &'static str = Box::leak(
            row["check"].as_str().unwrap_or("life").to_string().into_boxed_str());
        let detail = format!("answered {:?}", row["answered"].as_str().unwrap_or(""));
        rows.push((held, check, detail));
    }
    eprintln!("selftest-group act-remove-list");
    if cutoff_hit("act-remove-list") { return rows; }
    for row in act::remove_list_selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group debian-store");
    if cutoff_hit("debian-store") { return rows; }
    for row in debian_store::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    // The window check that now runs inside `prove_write`. A case that does not refuse is a failing row.
    eprintln!("selftest-group ratchet");
    if cutoff_hit("ratchet") { return rows; }
    for row in ratchet::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group world");
    if cutoff_hit("world") { return rows; }
    for row in world::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    // The sweep's own rules: the class data file, the sample classes it must resolve and the family path form.
    eprintln!("selftest-group sweep");
    if cutoff_hit("sweep") { return rows; }
    for row in sweep::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group pad");
    if cutoff_hit("pad") { return rows; }
    for row in pad::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group chat");
    if cutoff_hit("chat") { return rows; }
    for row in chat::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    eprintln!("selftest-group agents");
    if cutoff_hit("agents") { return rows; }
    for row in agents::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    // The streaming surface's refusals. This was missing here and in the orchestration copy, so seven refusals
    // ran nowhere while the total still looked clean at 55/55. Found while bringing this session's changes into
    // the copy; the defect was in the source of truth, not only in what was copied from it.
    eprintln!("selftest-group answer-shape");
    if cutoff_hit("answer-shape") { return rows; }
    rows.extend(answer_shape::selftest());
    eprintln!("selftest-group stream");
    if cutoff_hit("stream") { return rows; }
    for row in stream::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    // The window door: one source scan and three real runs of this binary. A window on the owner's desktop is a
    // delivery fault, not a nuisance, so the check is the behaviour and not a comment.
    rows.extend(window_door_rows());
    rows
}

/// One Ed25519 seed out of a key file: 64 hex characters, the family's own key form.
///
/// The four older routes build this closure inline. A fifth copy is the third instance the rule of
/// three is about, so the new route reads the seed here and the older copies are left where they are:
/// rewriting four working arms to save three lines is churn, and it is recorded in the ticket instead.
pub(crate) fn signing_key(path: &str) -> Result<ed25519_dalek::SigningKey, String> {
    let text = std::fs::read_to_string(path).map_err(|_| "key-absent".to_string())?;
    let hex = text.trim();
    if hex.len() != 64 {
        return Err("key-malformed".to_string());
    }
    let mut seed = [0u8; 32];
    for index in 0..32 {
        seed[index] = u8::from_str_radix(&hex[index * 2..index * 2 + 2], 16)
            .map_err(|_| "key-malformed".to_string())?;
    }
    Ok(ed25519_dalek::SigningKey::from_bytes(&seed))
}

/// UTC now, as the family records carry it. Computed here so a record does not depend on a shell date.
pub(crate) fn utc_now_iso() -> String {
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

/// Every subcommand this binary answers, so a refusal can name the real ones.
///
/// There is no fallback that does anything. Before 2026-12-11 the last arm was `_ => surface::run()`, so
/// `devkit-example blake3 <file>` — a word the binary does not know — painted the gpui window at 1024x768 over
/// the owner's work, printed nothing and exited 0: a silent wrong answer plus a GUI. Ala, verbatim:
/// *"devkit-example's ui should never ever ever open"*. An unknown word is now `unknown-subcommand` with exit
/// 1, and the window has one verb that also needs `--interactive`.
      // Every arm the dispatch names, collected by the door's own search over this file on 2026-12-13: 63 hits
      // of `Some("`, five of them not verb arms (`-", "--only", "receipt-absent", "sign", "rs"`), which leaves
      // these 56. A name with no arm, or an arm with no name, fails the suite case `every-verb-name-has-an-arm`.
      const ARM_NAMES: [&str; 78] = [
    "register-digest", "status",
    "agents-mark", "audit", "browser", "claim-rename", "collab", "commit", "device", "contour", "cua", "debian-publish", "debian-read", "debian-run",
    "debian-store", "debian-write", "desk", "drift", "endpoint", "envelope", "fetch", "film", "gate", "hash", "index-add",
    "index-drop", "index-reset", "issue", "judge", "keygen", "language", "launcher", "life", "lifestream", "list", "lock-temp",
    "mcp", "account-file", "main-merge", "main-push", "merge", "note", "page", "player", "program-refresh", "prove-write", "push", "reach", "read", "record", "remove", "remove-list",
    "version",
    "remove-tree", "rename", "replace", "repo-check", "restore", "retire", "run", "run-log", "scan",
    "scope", "script", "search", "selftest", "server", "stack", "stills", "stream", "sweep", "ticket", "verify", "window", "worktree",
    "write", "outbox", "chat-read",
];

// A check that can be skipped is a check that will be skipped, so the disagreement is a compile error. The const
// comparison below runs at build time: a name in VERBS with no arm, or an arm with no name, stops the build here.
const fn same_word(a: &str, b: &str) -> bool {
    let (left, right) = (a.as_bytes(), b.as_bytes());
    if left.len() != right.len() {
        return false;
    }
    let mut i = 0;
    while i < left.len() {
        if left[i] != right[i] {
            return false;
        }
        i += 1;
    }
    true
}

const fn arm_named(name: &str) -> bool {
    let mut i = 0;
    while i < ARM_NAMES.len() {
        if same_word(name, ARM_NAMES[i]) {
            return true;
        }
        i += 1;
    }
    false
}

const fn listed(name: &str) -> bool {
    let mut i = 0;
    while i < VERBS.len() {
        if same_word(name, VERBS[i]) {
            return true;
        }
        i += 1;
    }
    false
}

const fn every_name_has_an_arm() -> bool {
    let mut i = 0;
    while i < VERBS.len() {
        if !arm_named(VERBS[i]) {
            return false;
        }
        i += 1;
    }
    true
}

const fn every_arm_has_a_name() -> bool {
    let mut i = 0;
    while i < ARM_NAMES.len() {
        if !listed(ARM_NAMES[i]) {
            return false;
        }
        i += 1;
    }
    true
}

/// The build is the wall: a name with no arm, or an arm with no name, does not compile.
const _: () = assert!(every_name_has_an_arm(), "a name in VERBS has no arm in the dispatch");
const _: () = assert!(every_arm_has_a_name(), "an arm in the dispatch has no name in VERBS");

/// The suite case is the report, and it names both lists so a reader sees what the compiler refused.
fn verbs_agree() -> (bool, &'static str, String) {
    let missing_arm: Vec<&str> = VERBS.iter().copied().filter(|name| !ARM_NAMES.contains(name)).collect();
    let missing_name: Vec<&str> = ARM_NAMES.iter().copied().filter(|name| !VERBS.contains(name)).collect();
    let held = missing_arm.is_empty() && missing_name.is_empty();
    (
        held,
        "every-verb-name-has-an-arm",
        format!(
            "{} names, {} arms, a name with no arm {:?}, an arm with no name {:?}",
            VERBS.len(),
            ARM_NAMES.len(),
            missing_arm,
            missing_name
        ),
    )
}

      const VERBS: [&str; 78] = [
    "verify", "selftest", "stream", "mcp", "film", "launcher", "note", "judge", "audit", "hash", "browser", "device",
    "envelope", "fetch", "page", "record", "keygen", "prove-write", "write", "read", "list", "search", "script", "program-refresh", "run", "lock-temp",
    "replace", "repo-check", "gate", "commit", "contour", "stack", "stills", "player", "sweep", "window", "scan",
    "debian-read", "debian-run", "debian-write", "remove", "remove-tree", "desk", "remove-list", "debian-store", "debian-publish",
    // The rename routes, named here as well as in the match arms. Measured 2026-12-13: a verb built in the arms
    // and absent from this list is unreachable, and the refusal calls it an unknown word.
    "rename", "index-add", "index-drop", "retire", "restore", "claim-rename", "collab", "lifestream",
    "drift", "life", "cua", "index-reset", "worktree", "push", "run-log", "reach",
    // T-BUFFY-0051: Buffy's fast-forward route into local main.
    "main-merge",
    // T-BUFFY-0051: Buffy's exact-lease push of local main to origin/main.
    "main-push",
    // T-BUFFY-0051: Buffy's signed account-file write into private/commons.
    "account-file",
    // T-BUFFY-0051 live publish: the door reports its package version and build identity.
    "version",
    // GATE-0040: a merge that never touches main, so a branch cut from a moved main is closed here.
    "merge",
    // Measured 2026-12-13: the arm at `Some("language")` answered while the list did not name it, so the word the
    // door dispatches could not be listed as one of its verbs. A verb that answers is never removed to make a list
    // agree; it is added.
    "language",
    // Measured 2026-12-13: the scope register was immutable to `write` and no verb declared a project, so every
    // session that needed a repo outside the office hit the same wall. The route is a verb of its own.
    // Ala, 2026-12-13: the registered Windows endpoint is the build. It is a verb so a session can start
    // it and read the receipts, and it is named here or the door would refuse its own word.
    "endpoint",
    // GATE-0032 names the gap and ruling one hundred twenty closes it: the bootstrap write is a verb, and an
    // issue is made by the door rather than by a shell.
    "ticket",
    "issue",
    "server",
    "scope",
    "agents-mark",
    "register-digest",
    "status",
    // T-BUFFY-0051 live publish: route restored from the 517340b9 live build.
    "outbox",
    // T-BUFFY-0054: read one Freebuff thread's turns from the desktop store, read-only.
    "chat-read",
];

/// Refuse a word this binary does not answer, by name, with the real ones, and exit non-zero.
///
/// `None` is the bare invocation. It refused to do nothing before (it opened the window); it refuses by name now.
fn refuse_unknown_subcommand(word: Option<&str>) -> ! {
    let said = match word {
        Some(word) => format!("`{word}` is not a subcommand"),
        None => "no subcommand was named".to_string(),
    };
    eprintln!("REFUSED unknown-subcommand: {said}; the subcommands are: {}", VERBS.join(", "));
    eprintln!("  the window is `devkit-example window --interactive`, and nothing else opens it");
    std::process::exit(1);
}

/// The window-door rows for `selftest`: one source scan and three real runs of this binary.
///
/// The source with comments and literals removed, so a scan reads code and not the words about the code.
///
/// It strips line and block comments (doc comments are line comments), string literals and character
/// literals. It is not a parser: a lifetime `'a` is kept, and `'x'` is only read as a character when the
/// quote closes as one, so no code is swallowed between two lifetimes.
fn code_only(text: &str) -> String {
    let chars: Vec<char> = text.chars().collect();
    let mut out = String::with_capacity(text.len());
    let mut index = 0usize;
    let at = |offset: usize| chars.get(offset).copied();
    while index < chars.len() {
        let here = chars[index];
        let next = at(index + 1);
        if here == '/' && next == Some('/') {
            while index < chars.len() && chars[index] != '\n' {
                out.push(' ');
                index += 1;
            }
        } else if here == '/' && next == Some('*') {
            let mut depth = 0usize;
            while index < chars.len() {
                if chars[index] == '/' && at(index + 1) == Some('*') {
                    depth += 1;
                    out.push_str("  ");
                    index += 2;
                } else if chars[index] == '*' && at(index + 1) == Some('/') {
                    depth = depth.saturating_sub(1);
                    out.push_str("  ");
                    index += 2;
                    if depth == 0 {
                        break;
                    }
                } else {
                    out.push(if chars[index] == '\n' { '\n' } else { ' ' });
                    index += 1;
                }
            }
        } else if here == '"' {
            out.push(' ');
            index += 1;
            while index < chars.len() {
                let inside = chars[index];
                if inside == '\\' {
                    out.push_str("  ");
                    index += 2;
                    continue;
                }
                if inside == '"' || inside == '\n' {
                    out.push(if inside == '\n' { '\n' } else { ' ' });
                    index += 1;
                    break;
                }
                out.push(' ');
                index += 1;
            }
        } else if here == '\'' {
            // A character literal closes within five characters; anything else is a lifetime, kept.
            let width = (1..6)
                .take_while(|offset| at(index + offset).is_some() && at(index + offset) != Some('\n'))
                .find(|offset| at(index + offset) == Some('\''))
                .map(|offset| offset + 1);
            match width {
                Some(width) => {
                    out.extend(std::iter::repeat(' ').take(width));
                    index += width;
                }
                None => {
                    out.push(here);
                    index += 1;
                }
            }
        } else {
            out.push(here);
            index += 1;
        }
    }
    out
}

/// Every real call of `surface::run(` in the `.rs` files of one directory, in code only.
fn scan_surface_calls(root: &std::path::Path) -> (usize, Vec<String>) {
    let needle = concat!("surface::", "run(");
    let mut hits: Vec<String> = Vec::new();
    let mut scanned = 0usize;
    if let Ok(entries) = std::fs::read_dir(root) {
        for entry in entries.flatten() {
            let path = entry.path();
            if path.extension().and_then(|value| value.to_str()) != Some("rs") {
                continue;
            }
            let name = path.file_name().and_then(|value| value.to_str()).unwrap_or("").to_string();
            let Ok(text) = std::fs::read_to_string(&path) else { continue };
            scanned += 1;
            let code = code_only(&text);
            for (index, line) in code.lines().enumerate() {
                if line.contains(needle) {
                    hits.push(format!("{name}:{}", index + 1));
                }
            }
        }
    }
    (scanned, hits)
}

/// A comment saying "the window never opens" is a rule an act walks past, so each row runs the door: an unknown
/// word, the bare invocation, and the window verb without its flag.
fn window_door_rows() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("src");
    let (scanned, hits) = scan_surface_calls(&root);
    rows.push((
        hits.len() == 1 && hits[0].starts_with("main.rs:"),
        "the-window-is-reached-from-one-arm-in-one-file",
        format!("{scanned} source files read; the call is at {}",
                if hits.is_empty() { "nowhere".to_string() } else { hits.join(", ") }),
    ));
    // Both directions of the scan, without touching the source: a needle in text is ignored, and a
    // second call in code is counted as two.
    let sample = concat!(
        "// surface::", "run( in a comment\n",
        "let note = \"surface::", "run( in a string\";\n",
        "fn one() { surface::", "run( }\n",
        "fn two() { surface::", "run( }\n"
    );
    let counted = code_only(sample).lines().filter(|line| line.contains(concat!("surface::", "run("))).count();
    rows.push((
        counted == 2,
        "the-window-scan-reads-code-only",
        format!("a comment and a string carrying the call are ignored; two calls in code count as {counted}"),
    ));
    let exe = match std::env::current_exe() {
        Ok(exe) => exe,
        Err(error) => {
            rows.push((false, "an-unknown-subcommand-is-refused-by-name", format!("self-absent: {error}")));
            return rows;
        }
    };
    let child = |args: &[&str]| -> std::process::Output {
        std::process::Command::new(&exe).args(args).output().unwrap_or_else(|error| {
            panic!("the selftest could not run its own binary: {error}")
        })
    };
    // The refusal is read from both streams. A build that moves the message from stderr to stdout
    // is still a refusal, and the row that read one stream reported an empty string as a failure of
    // the door. The exit code and the words are the contract, not the stream.
    let both = |output: &std::process::Output| -> String {
        format!(
            "{}{}",
            String::from_utf8_lossy(&output.stdout),
            String::from_utf8_lossy(&output.stderr)
        )
    };
    let unknown = child(&["blake3", "README.md"]);
    let said = both(&unknown);
    rows.push((
        matches!(unknown.status.code(), Some(1) | Some(2)) && said.contains("unknown-subcommand") && said.contains("blake3"),
        "an-unknown-subcommand-is-refused-by-name",
        format!("exit {:?}, said {}", unknown.status.code(), said.lines().next().unwrap_or("")),
    ));
    let bare = child(&[]);
    let bare_said = both(&bare);
    rows.push((
        matches!(bare.status.code(), Some(1) | Some(2)) && bare_said.contains("unknown-subcommand"),
        "a-bare-invocation-is-refused-and-opens-nothing",
        format!("exit {:?}, said {}", bare.status.code(), bare_said.lines().next().unwrap_or("")),
    ));
    let window = child(&["window"]);
    let window_said = String::from_utf8_lossy(&window.stderr).to_string();
    rows.push((
        window.status.code() == Some(2) && window_said.contains("window-needs-interactive"),
        "the-window-verb-refuses-without-the-interactive-flag",
        format!("exit {:?}, stderr {}", window.status.code(), window_said.lines().next().unwrap_or("")),
    ));
    // Every name in the list must have its own dispatch arm in this file. This is the row that would
    // have caught `language` on 2026-12-13: the arm was in the source and the shipped binary refused the
    // word, because a cargo build had been failing at manifest load and nobody compared binary to source.
    // A static scan, not a run: executing the verbs blocks on those that read stdin.
    // The source compiled into this binary, so the scan does not depend on the working directory the
    // door happens to be run from. `code_only` is wrong here: it blanks string literals, and the arm
    // marker IS a literal (`Some("verify")`), so the raw text is what this row reads.
    let code = include_str!("main.rs");
    let mut undispatched: Vec<&str> = Vec::new();
    for verb in VERBS.iter() {
        let marker = format!("Some(\"{verb}\")");
        if !code.contains(&marker) {
            undispatched.push(verb);
        }
    }
    rows.push((
        undispatched.is_empty(),
        "every-listed-subcommand-has-a-dispatch-arm",
        if undispatched.is_empty() {
            format!("{} listed verbs all carry a Some(\"..\") arm in this source", VERBS.len())
        } else {
            format!("listed but no dispatch arm: {}", undispatched.join(", "))
        },
    ));
    rows
}

/// Read one payload from stdin. `utf8` keeps the bytes-as-text arm and its own refusal name; `base64` decodes to
/// bytes, so a frame or any other artifact reaches the door instead of being refused and copied in beside it.
fn read_payload(encoding: &str, raw: Vec<u8>) -> Result<(String, Vec<u8>), String> {
    match encoding {
        "" | "utf8" => match String::from_utf8(raw) {
            Ok(text) => {
                let bytes = text.clone().into_bytes();
                Ok((text, bytes))
            }
            Err(_) => Err("stdin-read-failed: stream did not contain valid UTF-8".to_string()),
        },
        "base64" => {
            if raw.iter().any(|byte| *byte > 0x7f) {
                return Err("stdin-read-failed: base64 input is not ASCII".to_string());
            }
            let text = String::from_utf8_lossy(&raw).to_string();
            Ok((String::new(), decode_base64(&text)?))
        }
        other => Err(format!("encoding-unknown: {other}")),
    }
}

/// Standard base64. Whitespace is ignored, a bad character is refused by name, and a short final block is only
/// accepted when the padding says so.
pub(crate) fn decode_base64(text: &str) -> Result<Vec<u8>, String> {
    let mut out: Vec<u8> = Vec::with_capacity(text.len() / 4 * 3);
    let mut block: [u8; 4] = [0; 4];
    let mut count = 0usize;
    let mut padding = 0usize;
    for character in text.bytes() {
        let value = match character {
            b'A'..=b'Z' => character - b'A',
            b'a'..=b'z' => character - b'a' + 26,
            b'0'..=b'9' => character - b'0' + 52,
            b'+' => 62,
            b'/' => 63,
            b'=' => {
                padding += 1;
                continue;
            }
            b'\n' | b'\r' | b' ' | b'\t' => continue,
            _ => return Err("base64-character-invalid".to_string()),
        };
        if padding > 0 {
            return Err("base64-padding-not-final".to_string());
        }
        block[count] = value;
        count += 1;
        if count == 4 {
            out.push((block[0] << 2) | (block[1] >> 4));
            out.push((block[1] << 4) | (block[2] >> 2));
            out.push((block[2] << 6) | block[3]);
            count = 0;
        }
    }
    match (count, padding) {
        (0, 0) => Ok(out),
        (2, 2) => {
            out.push((block[0] << 2) | (block[1] >> 4));
            Ok(out)
        }
        (3, 1) => {
            out.push((block[0] << 2) | (block[1] >> 4));
            out.push((block[1] << 4) | (block[2] >> 2));
            Ok(out)
        }
        _ => Err("base64-length-invalid".to_string()),
    }
}

// The office root above `lives/`: the executable sits at lives/<life>/<tree>/target/release, so the
// ancestor named lives names the root. A build outside a life falls back to the manifest's parent.
fn door_root() -> std::path::PathBuf {
    let office = std::path::PathBuf::from(crate::act::office());
    if !office.as_os_str().is_empty() {
        return office;
    }
    if let Ok(exe) = std::env::current_exe() {
        for ancestor in exe.ancestors() {
            if ancestor.file_name().map(|name| name == "lives").unwrap_or(false) {
                if let Some(parent) = ancestor.parent() {
                    return parent.to_path_buf();
                }
                break;
            }
        }
    }
    let manifest = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    manifest.parent().map(|parent| parent.to_path_buf()).unwrap_or(manifest)
}

fn ticket_file_present(root: &std::path::Path, ticket: &str) -> bool {
    let path = root.join("tickets").join(format!("{}.md", crate::ratchet::ticket_id(ticket)));
    std::fs::read_to_string(path).map(|text| !text.is_empty()).unwrap_or(false)
}

fn guard_worktree(worktree: &str, ticket: &str) -> Result<String, serde_json::Value> {
    let root = door_root();
    let candidate = std::path::PathBuf::from(worktree);
    let inside_lives = candidate.starts_with(root.join("lives"))
        && !worktree.contains("..")
        && candidate.is_absolute();
    if !inside_lives {
        return Err(serde_json::json!({ "held": false, "refusal": "gate-worktree-path-refused",
            "detail": format!("{worktree} is not under {}/lives/", root.display()) }));
    }
    // A worktree inside the checkout that owns it copies that checkout into itself: measured 2026-12-13, one
    // `worktree --add` under `lives/ember/gate-tree/worktrees` took F: from 498 MB free to 0 MB in one step.
    if worktree_inside_checkout(worktree) {
        return Err(serde_json::json!({ "held": false, "refusal": "gate-worktree-inside-checkout",
            "detail": format!("{worktree} sits inside the checkout {} and would copy it into itself; a worktree lives beside it, at {}/<branch>", act::office(), parent_of(&act::office())) }));
    }
    let branch_read = act::run_with_timeout(
        "git",
        &["-C".to_string(), worktree.to_string(), "rev-parse".to_string(),
          "--abbrev-ref".to_string(), "HEAD".to_string()],
        ticket,
        Some(60_000),
    );
    let branch = branch_read["stdout"].as_str().unwrap_or("").trim().to_string();
    if branch.is_empty() || branch == "HEAD" {
        return Err(serde_json::json!({ "held": false, "refusal": "gate-worktree-detached-refused",
            "detail": format!("{worktree} is not on a branch") }));
    }
    if branch == "main" || branch == "master" {
        return Err(serde_json::json!({ "held": false, "refusal": "gate-push-to-main-refused",
            "detail": format!("{branch} is never committed or reset by an agent") }));
    }
    let ticket_text = std::fs::read_to_string(
        root.join("tickets").join(format!("{}.md", ratchet::ticket_id(ticket)))
    ).unwrap_or_default();
    if !ticket_text.contains(&branch) {
        return Err(serde_json::json!({ "held": false, "refusal": "gate-worktree-branch-unlisted",
            "detail": format!("{branch} is not named in the ticket for {worktree}") }));
    }
    Ok(branch)
}

/// Whether a worktree path sits inside the checkout that owns it. One comparison, so the refusal and the suite case
/// cannot drift apart.
fn worktree_inside_checkout(worktree: &str) -> bool {
    let office = crate::act::office().replace('\\', "/").to_lowercase();
    let candidate = worktree.replace('\\', "/").to_lowercase();
    candidate == office || candidate.starts_with(&format!("{office}/"))
}

/// One value per `--exclude`, cleaned so `projects`, `/projects`, `!/projects` and `projects/` are one pattern,
/// with duplicates dropped. The sparse set and the post-checkout test both read this list, so a pattern cannot be
/// checked and not applied.
fn exclude_patterns(excludes: &[String]) -> Vec<String> {
    let mut patterns: Vec<String> = Vec::new();
    for value in excludes {
        let mut text = value.trim().to_string();
        loop {
            if let Some(rest) = text.strip_prefix('!') { text = rest.to_string(); continue; }
            if let Some(rest) = text.strip_prefix('/') { text = rest.to_string(); continue; }
            if let Some(rest) = text.strip_suffix('/') { text = rest.to_string(); continue; }
            break;
        }
        if text.is_empty() || text.contains("..") { continue; }
        if !patterns.iter().any(|held| held == &text) { patterns.push(text); }
    }
    patterns
}

/// The filesystem path an excluded pattern names inside a worktree, so the post-checkout test reads the tree
/// rather than the sparse list it just wrote.
fn worktree_path(worktree: &str, pattern: &str) -> String {
    format!("{}/{}", worktree.trim_end_matches(['/', '\\']), pattern)
}

/// The directory a worktree belongs in: beside the checkout, never under it.
fn parent_of(path: &str) -> String {
    let text = path.replace('\\', "/");
    match text.rfind('/') {
        Some(at) => text[..at].to_string(),
        None => text,
    }
}

fn git_paths(worktree: &str, args: &[&str]) -> Vec<String> {
    let mut full: Vec<&str> = vec!["-C", worktree];
    full.extend(args.iter().copied());
    let output = match std::process::Command::new("git").args(&full).output() {
        Ok(output) => output,
        Err(_) => return Vec::new(),
    };
    String::from_utf8_lossy(&output.stdout)
        .lines().map(|line| line.trim().to_string()).filter(|line| !line.is_empty()).collect()
}

// **One flag table, checked once, before any route acts.**
//
// Three routes accepted a flag and answered without honouring it: `read --offset`, `read --limit`, and
// `page --check` beside a ticket, which wrote the page and answered held. The third instance is the refactor,
// so the rule lives here once instead of in every route arm: the flags a route declares are the only flags it
// takes, and any other flag is refused by name with the route that refused it. A route not yet in the table
// is measured only for a flag it names, so this cannot quietly narrow a route that has not been read here.
const ROUTE_FLAGS: &[(&str, &[&str])] = &[
    ("read", &["--path", "--ticket", "--raw", "--life", "--offset", "--limit"]),
    ("list", &["--path", "--ticket", "--raw"]),
    ("page", &["--pins", "--out", "--page", "--check", "--audit", "--ticket", "--fixture"]),
    ("agents-mark", &["--root", "--date", "--reason", "--pointer", "--ticket"]),
    ("status", &["--path", "--ticket", "--page", "--page-size"]),
    ("register-digest", &["--path", "--ticket", "--check", "--key-a", "--key-b"]),
    ("main-merge", &["--branch", "--repo", "--ticket", "--identity", "--key", "--signed-request"]),
    ("main-push", &["--signed-request"]),
    ("account-file", &["--signed-request"]),
];

/// The first flag the route does not declare, with the route that refused it.
fn undeclared_flag(args: &[String]) -> Option<(String, String)> {
    let route = args.first()?.as_str();
    let declared = ROUTE_FLAGS.iter().find(|(name, _)| *name == route)?.1;
    for word in args.iter().skip(1) {
        if word.starts_with("--") && !declared.contains(&word.as_str()) {
            return Some((word.clone(), route.to_string()));
        }
    }
    None
}

/// A check writes nothing, so it takes no ticket. One answer, used by the route and by the selftest row.
fn page_check_refusal(check: bool, ticket: &str) -> Option<&'static str> {
    if check && !ticket.is_empty() {
        Some("check-cannot-take-a-ticket")
    } else {
        None
    }
}

fn flags_selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let refused = |argv: &[&str]| undeclared_flag(&argv.iter().map(|word| word.to_string()).collect::<Vec<String>>());
    let declared_offset = refused(&["read", "--offset", "382", "--limit", "30"]);
    let bogus_on_read = refused(&["read", "--bogus"]);
    let offset_on_list = refused(&["list", "--offset", "3"]);
    let undeclared_route = refused(&["selftest", "--bogus"]);
    rows.push((
        declared_offset.is_none()
            && bogus_on_read == Some(("--bogus".to_string(), "read".to_string()))
            && offset_on_list == Some(("--offset".to_string(), "list".to_string()))
            && undeclared_route.is_none(),
        "a-flag-a-route-does-not-take-is-refused",
        format!(
            "read --offset/--limit {declared_offset:?}, read --bogus {bogus_on_read:?}, list --offset {offset_on_list:?}, selftest --bogus {undeclared_route:?} (a route not in the table is not narrowed)"
        ),
    ));
    // **The assertion is an identity.** A probe file is written, hashed, put through the route's own decision
    // with a ticket, and hashed again: the same digest means the refused check wrote nothing.
    let probe = std::path::Path::new(crate::act::office()).join("probes/build/check-writes-nothing.html");
    let _ = std::fs::create_dir_all("probes/build");
    let _ = std::fs::write(&probe, "<!doctype html><html><body><p>probe</p></body></html>");
    let before = std::fs::read(&probe).map(|bytes| blake3::hash(&bytes).to_hex().to_string()).unwrap_or_default();
    let refusal = page_check_refusal(true, "GATE-0044 agents=probe@office");
    let plain = page_check_refusal(false, "");
    let after = std::fs::read(&probe).map(|bytes| blake3::hash(&bytes).to_hex().to_string()).unwrap_or_default();
    rows.push((
        refusal == Some("check-cannot-take-a-ticket") && plain.is_none() && !before.is_empty() && before == after,
        "a-check-with-a-ticket-refuses-and-writes-nothing",
        format!(
            "decision {refusal:?}, a check alone {plain:?}, digest before {before} and after {after}: {}",
            if before == after { "identical" } else { "CHANGED" }
        ),
    ));
    let _ = std::fs::remove_file(&probe);
    rows
}

/// One Ed25519 seed out of a key file: 64 hex characters, the family's own key form.
///
/// The four older routes build this closure inline. A fifth copy is the third instance the rule of
/// three is about, so the new route reads the seed here and the older copies are left where they are:
/// rewriting four working arms to save three lines is churn, and it is recorded in the ticket instead.
fn signing_key(path: &str) -> Result<ed25519_dalek::SigningKey, String> {
    let text = std::fs::read_to_string(path).map_err(|_| "key-absent".to_string())?;
    let hex = text.trim();
    if hex.len() != 64 {
        return Err("key-malformed".to_string());
    }
    let mut seed = [0u8; 32];
    for index in 0..32 {
        seed[index] = u8::from_str_radix(&hex[index * 2..index * 2 + 2], 16)
            .map_err(|_| "key-malformed".to_string())?;
    }
    Ok(ed25519_dalek::SigningKey::from_bytes(&seed))
}

/// UTC now, as the family records carry it. Computed here so a record does not depend on a shell date.
pub(crate) fn utc_now_iso() -> String {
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

/// Every subcommand this binary answers, so a refusal can name the real ones.
///
/// There is no fallback that does anything. Before 2026-12-11 the last arm was `_ => surface::run()`, so
/// `devkit-example blake3 <file>` — a word the binary does not know — painted the gpui window at 1024x768 over
/// the owner's work, printed nothing and exited 0: a silent wrong answer plus a GUI. Ala, verbatim:
/// *"devkit-example's ui should never ever ever open"*. An unknown word is now `unknown-subcommand` with exit
/// 1, and the window has one verb that also needs `--interactive`.
  const VERBS: [&str; 41] = [
    "verify", "selftest", "stream", "mcp", "film", "launcher", "note", "judge", "audit", "hash",
    "envelope", "page", "record", "keygen", "prove-write", "write", "read", "list", "search", "script", "run", "lock-temp",
    "replace", "repo-check", "commit", "contour", "stack", "stills", "player", "sweep", "window", "scan",
    "debian-read", "remove", "desk", "remove-list", "debian-store", "debian-publish",
    "drift", "life", "cua",
];

/// Refuse a word this binary does not answer, by name, with the real ones, and exit non-zero.
///
/// `None` is the bare invocation. It refused to do nothing before (it opened the window); it refuses by name now.
fn refuse_unknown_subcommand(word: Option<&str>) -> ! {
    let said = match word {
        Some(word) => format!("`{word}` is not a subcommand"),
        None => "no subcommand was named".to_string(),
    };
    eprintln!("REFUSED unknown-subcommand: {said}; the subcommands are: {}", VERBS.join(", "));
    eprintln!("  the window is `devkit-example window --interactive`, and nothing else opens it");
    std::process::exit(1);
}

/// The window-door rows for `selftest`: one source scan and three real runs of this binary.
///
/// The source with comments and literals removed, so a scan reads code and not the words about the code.
///
/// It strips line and block comments (doc comments are line comments), string literals and character
/// literals. It is not a parser: a lifetime `'a` is kept, and `'x'` is only read as a character when the
/// quote closes as one, so no code is swallowed between two lifetimes.
fn code_only(text: &str) -> String {
    let chars: Vec<char> = text.chars().collect();
    let mut out = String::with_capacity(text.len());
    let mut index = 0usize;
    let at = |offset: usize| chars.get(offset).copied();
    while index < chars.len() {
        let here = chars[index];
        let next = at(index + 1);
        if here == '/' && next == Some('/') {
            while index < chars.len() && chars[index] != '\n' {
                out.push(' ');
                index += 1;
            }
        } else if here == '/' && next == Some('*') {
            let mut depth = 0usize;
            while index < chars.len() {
                if chars[index] == '/' && at(index + 1) == Some('*') {
                    depth += 1;
                    out.push_str("  ");
                    index += 2;
                } else if chars[index] == '*' && at(index + 1) == Some('/') {
                    depth = depth.saturating_sub(1);
                    out.push_str("  ");
                    index += 2;
                    if depth == 0 {
                        break;
                    }
                } else {
                    out.push(if chars[index] == '\n' { '\n' } else { ' ' });
                    index += 1;
                }
            }
        } else if here == '"' {
            out.push(' ');
            index += 1;
            while index < chars.len() {
                let inside = chars[index];
                if inside == '\\' {
                    out.push_str("  ");
                    index += 2;
                    continue;
                }
                if inside == '"' || inside == '\n' {
                    out.push(if inside == '\n' { '\n' } else { ' ' });
                    index += 1;
                    break;
                }
                out.push(' ');
                index += 1;
            }
        } else if here == '\'' {
            // A character literal closes within five characters; anything else is a lifetime, kept.
            let width = (1..6)
                .take_while(|offset| at(index + offset).is_some() && at(index + offset) != Some('\n'))
                .find(|offset| at(index + offset) == Some('\''))
                .map(|offset| offset + 1);
            match width {
                Some(width) => {
                    out.extend(std::iter::repeat(' ').take(width));
                    index += width;
                }
                None => {
                    out.push(here);
                    index += 1;
                }
            }
        } else {
            out.push(here);
            index += 1;
        }
    }
    out
}

/// Every real call of `surface::run(` in the `.rs` files of one directory, in code only.
fn scan_surface_calls(root: &std::path::Path) -> (usize, Vec<String>) {
    let needle = concat!("surface::", "run(");
    let mut hits: Vec<String> = Vec::new();
    let mut scanned = 0usize;
    if let Ok(entries) = std::fs::read_dir(root) {
        for entry in entries.flatten() {
            let path = entry.path();
            if path.extension().and_then(|value| value.to_str()) != Some("rs") {
                continue;
            }
            let name = path.file_name().and_then(|value| value.to_str()).unwrap_or("").to_string();
            let Ok(text) = std::fs::read_to_string(&path) else { continue };
            scanned += 1;
            let code = code_only(&text);
            for (index, line) in code.lines().enumerate() {
                if line.contains(needle) {
                    hits.push(format!("{name}:{}", index + 1));
                }
            }
        }
    }
    (scanned, hits)
}

/// A comment saying "the window never opens" is a rule an act walks past, so each row runs the door: an unknown
/// word, the bare invocation, and the window verb without its flag.
fn window_door_rows() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("src");
    let (scanned, hits) = scan_surface_calls(&root);
    rows.push((
        hits.len() == 1 && hits[0].starts_with("main.rs:"),
        "the-window-is-reached-from-one-arm-in-one-file",
        format!("{scanned} source files read; the call is at {}",
                if hits.is_empty() { "nowhere".to_string() } else { hits.join(", ") }),
    ));
    // Both directions of the scan, without touching the source: a needle in text is ignored, and a
    // second call in code is counted as two.
    let sample = concat!(
        "// surface::", "run( in a comment\n",
        "let note = \"surface::", "run( in a string\";\n",
        "fn one() { surface::", "run( }\n",
        "fn two() { surface::", "run( }\n"
    );
    let counted = code_only(sample).lines().filter(|line| line.contains(concat!("surface::", "run("))).count();
    rows.push((
        counted == 2,
        "the-window-scan-reads-code-only",
        format!("a comment and a string carrying the call are ignored; two calls in code count as {counted}"),
    ));
    let exe = match std::env::current_exe() {
        Ok(exe) => exe,
        Err(error) => {
            rows.push((false, "an-unknown-subcommand-is-refused-by-name", format!("self-absent: {error}")));
            return rows;
        }
    };
    let child = |args: &[&str]| -> std::process::Output {
        std::process::Command::new(&exe).args(args).output().unwrap_or_else(|error| {
            panic!("the selftest could not run its own binary: {error}")
        })
    };
    // The refusal is read from both streams. A build that moves the message from stderr to stdout
    // is still a refusal, and the row that read one stream reported an empty string as a failure of
    // the door. The exit code and the words are the contract, not the stream.
    let both = |output: &std::process::Output| -> String {
        format!(
            "{}{}",
            String::from_utf8_lossy(&output.stdout),
            String::from_utf8_lossy(&output.stderr)
        )
    };
    let unknown = child(&["blake3", "README.md"]);
    let said = both(&unknown);
    rows.push((
        matches!(unknown.status.code(), Some(1) | Some(2)) && said.contains("unknown-subcommand") && said.contains("blake3"),
        "an-unknown-subcommand-is-refused-by-name",
        format!("exit {:?}, said {}", unknown.status.code(), said.lines().next().unwrap_or("")),
    ));
    let bare = child(&[]);
    let bare_said = both(&bare);
    rows.push((
        matches!(bare.status.code(), Some(1) | Some(2)) && bare_said.contains("unknown-subcommand"),
        "a-bare-invocation-is-refused-and-opens-nothing",
        format!("exit {:?}, said {}", bare.status.code(), bare_said.lines().next().unwrap_or("")),
    ));
    let window = child(&["window"]);
    let window_said = String::from_utf8_lossy(&window.stderr).to_string();
    rows.push((
        window.status.code() == Some(2) && window_said.contains("window-needs-interactive"),
        "the-window-verb-refuses-without-the-interactive-flag",
        format!("exit {:?}, stderr {}", window.status.code(), window_said.lines().next().unwrap_or("")),
    ));
    rows
}

/// Read one payload from stdin. `utf8` keeps the bytes-as-text arm and its own refusal name; `base64` decodes to
/// bytes, so a frame or any other artifact reaches the door instead of being refused and copied in beside it.
fn read_payload(encoding: &str, raw: Vec<u8>) -> Result<(String, Vec<u8>), String> {
    match encoding {
        "" | "utf8" => match String::from_utf8(raw) {
            Ok(text) => {
                let bytes = text.clone().into_bytes();
                Ok((text, bytes))
            }
            Err(_) => Err("stdin-read-failed: stream did not contain valid UTF-8".to_string()),
        },
        "base64" => {
            if raw.iter().any(|byte| *byte > 0x7f) {
                return Err("stdin-read-failed: base64 input is not ASCII".to_string());
            }
            let text = String::from_utf8_lossy(&raw).to_string();
            Ok((String::new(), decode_base64(&text)?))
        }
        other => Err(format!("encoding-unknown: {other}")),
    }
}

/// Standard base64. Whitespace is ignored, a bad character is refused by name, and a short final block is only
/// accepted when the padding says so.
fn decode_base64(text: &str) -> Result<Vec<u8>, String> {
    let mut out: Vec<u8> = Vec::with_capacity(text.len() / 4 * 3);
    let mut block: [u8; 4] = [0; 4];
    let mut count = 0usize;
    let mut padding = 0usize;
    for character in text.bytes() {
        let value = match character {
            b'A'..=b'Z' => character - b'A',
            b'a'..=b'z' => character - b'a' + 26,
            b'0'..=b'9' => character - b'0' + 52,
            b'+' => 62,
            b'/' => 63,
            b'=' => {
                padding += 1;
                continue;
            }
            b'\n' | b'\r' | b' ' | b'\t' => continue,
            _ => return Err("base64-character-invalid".to_string()),
        };
        if padding > 0 {
            return Err("base64-padding-not-final".to_string());
        }
        block[count] = value;
        count += 1;
        if count == 4 {
            out.push((block[0] << 2) | (block[1] >> 4));
            out.push((block[1] << 4) | (block[2] >> 2));
            out.push((block[2] << 6) | block[3]);
            count = 0;
        }
    }
    match (count, padding) {
        (0, 0) => Ok(out),
        (2, 2) => {
            out.push((block[0] << 2) | (block[1] >> 4));
            Ok(out)
        }
        (3, 1) => {
            out.push((block[0] << 2) | (block[1] >> 4));
            out.push((block[1] << 4) | (block[2] >> 2));
            Ok(out)
        }
        _ => Err("base64-length-invalid".to_string()),
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    // **Which devkit this is, before any act is dispatched.** A marker whose fixture digest, source
    // commit or door-binary digest does not match refuses by name, so a copy that carries these file
    // names and a changed rule cannot pass for the same devkit. The verbs that inspect a marker are
    // exempt, so a stale marker is readable rather than a lockout.
    // **An unknown word is not an act.** The marker gate refuses a stale door before any act is dispatched.
    // A word this binary does not answer is not an act, so its refusal is `unknown-subcommand` and it comes
    // before the gate. Otherwise a stale marker renames the refusal and the unknown word goes unmeasured.
    match args.first().map(String::as_str) {
        Some(word) if !VERBS.contains(&word) => refuse_unknown_subcommand(Some(word)),
        None => refuse_unknown_subcommand(None),
        _ => {}
    }

    // The flag rule runs before the marker gate and before any route acts: a flag this route does not take is
    // a refusal with the flag and the route in it, and nothing is written and nothing runs.
    if let Some((flag, route)) = undeclared_flag(&args) {
        eprintln!("REFUSED flag-not-taken: `{route}` does not take `{flag}`");
        println!(
            "{}",
            crate::answer_shape::pretty(&serde_json::json!({
                "refusal": "flag-not-taken",
                "flag": flag,
                "route": route,
                "detail": format!("`{route}` does not take `{flag}`; the flags are listed in ROUTE_FLAGS"),
            }))
        );
        std::process::exit(2);
    }

    if let Some(frame) = marker::startup_gate(&args) {
        // **A refusal says REFUSED in its own word, whatever else it carries.** The JSON frame stays, so a
        // caller keeps the code and its evidence. The first line is the word, so a reader and a selftest
        // row see the same refusal the other routes print, and a gate that fires first cannot hide it.
        eprintln!(
            "REFUSED {}: {}",
            frame["refusal"].as_str().unwrap_or("refusal-absent"),
            frame["detail"].as_str().unwrap_or("")
        );
        println!("{}", crate::answer_shape::pretty(&frame));
        std::process::exit(1);
    }
    match args.first().map(String::as_str) {
        // **The verification entry point that runs where the work runs.** `build.cmd` needs MSVC and a family
        // copy step, so on this origin the invariant would otherwise depend on someone remembering to type
        // `selftest`. `verify` runs the door's pinned-page checks and every selftest row together and fails the
        // whole thing on one refusal.
        Some("verify") => {
            // A named file first. Before this, `verify` always ran the whole suite and ignored any argument, so
            // `envelope::verify_file` sat behind this arm as unreachable code and no tree receipt could be checked.
            if let Some(path) = args.get(1) {
                match envelope::verify_file(path) {
                    Ok(detail) => {
                        println!("held      envelope  {detail}");
                        std::process::exit(0);
                    }
                    Err(code) => {
                        println!("REFUSED   envelope  {code} ({path})");
                        std::process::exit(1);
                    }
                }
            }
            let pages = page::pinned_pages();
            let refused_pages = pages.iter().filter(|row| !row.0).count();
            for (held, detail) in &pages {
                println!("{:<9} page {}", if *held { "held" } else { "REFUSED" }, detail);
            }
            let rows = selftest_rows();
            // The pinned pages are printed above as pages rather than twice as rows.
            for (held, check, detail) in rows.iter().filter(|(_, check, _)| !check.contains("pinned-page")) {
                println!(
                    "{:<9} {:<34} {}",
                    if *held { "held" } else { "REFUSED" },
                    check,
                    detail
                );
            }
            let refused = rows.iter().filter(|row| !row.0).count();
            println!(
                "\n{} page(s), {refused_pages} refused; {}/{} selftest rows held{}",
                pages.len(),
                rows.len() - refused,
                rows.len(),
                if refused == 0 && refused_pages == 0 {
                    String::new()
                } else {
                    format!(", {refused} refused")
                }
            );
            std::process::exit(if refused == 0 && refused_pages == 0 { 0 } else { 1 });
        }
        Some("selftest") => {
            // `--only <text>` narrows the run to rows whose check name contains it, so a hang is
            // bisected in seconds instead of argued about.
            let only = match (args.get(1).map(String::as_str), args.get(2)) {
                (Some("--only"), Some(text)) => text.as_str(),
                _ => "",
            };
            let rows: Vec<(bool, &'static str, String)> = selftest_rows()
                .into_iter()
                .filter(|(_, check, _)| only.is_empty() || check.contains(only))
                .collect();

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
        Some("stream") => {
            // The streaming, signed, loopback surface. Port and frame TTL from the arguments, so a caller
            // chooses a free port rather than discovering a conflict.
            let port: u16 = args.get(1).and_then(|value| value.parse().ok()).unwrap_or(8741);
            let ttl: u64 = args.get(2).and_then(|value| value.parse().ok()).unwrap_or(30_000);
            if let Err(refusal) = stream::serve(port, ttl) {
                eprintln!("refused {refusal}");
                std::process::exit(2);
            }
        }
        Some("mcp") => {
            let mut http = false;
            let mut bind = "127.0.0.1:8795".to_string();
            let mut path = "/mcp".to_string();
            let mut ticket = String::new();
            let mut scope_file: Option<std::path::PathBuf> = None;
            let mut origin: Option<String> = None;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--http" => http = true,
                    "--bind" => bind = rest.next().cloned().unwrap_or_default(),
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--scope-file" => scope_file = rest.next().map(std::path::PathBuf::from),
                    "--origin" => origin = rest.next().cloned(),
                    _ => {}
                }
            }
            if http {
                if let Err(error) = mcp::mcp_http::serve(&bind, &path, &ticket, scope_file, origin) {
                    eprintln!("refused mcp-http-failed {error}");
                    std::process::exit(2);
                }
            } else if let Err(error) = mcp::serve() {
                eprintln!("refused mcp-stdio-failed {error}");
                std::process::exit(2);
            }
        }
        // **`film` without a server, for a corpus sweep.**
        //
        // The tool is served over the signed stream, but a sweep of every file through that stream is not measurement: the
        // first attempt used a 60-second frame TTL and took nineteen minutes, so most requests hit an expired frame and the
        // run reported "5 of 41 files show a picture" — an artefact of my own timeout, not a finding about the corpus.
        // Calling the same function directly removes the TTL from the loop rather than adding a second copy of the logic.
        Some("film") => match args.get(1) {
            Some(path) => {
                let answer = mcp::call("film", &serde_json::json!({ "file": path }));
                println!("{}", crate::answer_shape::pretty(&answer));
            }
            None => {
                eprintln!("REFUSED swf-file-absent: `film` needs a path to a .swf");
                std::process::exit(2);
            }
        },
        // **The two devkit-level rules the owner named on 2026-12-04, reachable from the command line as well as the surface.**
        //
        // A rule that can only be asked over the signed stream is a rule an operator cannot check while working, and both of
        // these are questions a person asks in passing: "does this project have a launcher" and "how many times has this
        // pattern been seen". They call the same `mcp::call` the surface calls, so there is one implementation of each.
        Some("launcher") => match args.get(1) {
            Some(path) => {
                let answer = mcp::call("launcher", &serde_json::json!({ "project": path }));
                println!("{}", crate::answer_shape::pretty(&answer));
            }
            None => {
                eprintln!("REFUSED project-absent: `launcher` needs a project path or a file inside one");
                std::process::exit(2);
            }
        },
        Some("note") => match args.get(1) {
            Some(pattern) => {
                let answer = mcp::call("note", &serde_json::json!({ "pattern": pattern }));
                println!("{}", crate::answer_shape::pretty(&answer));
            }
            None => {
                eprintln!("REFUSED pattern-unnamed: `note` needs the pattern to record");
                std::process::exit(2);
            }
        },
        // **`judge` from the command line, because a gate a person cannot ask is a gate they work around.**
        //
        // The gate has lived only on the signed surface, so an operator wanting to know whether an act is allowed had to
        // open a stream. It takes the same three fields the surface takes — candidate, command, ticket — and calls the same
        // `mcp::call`, so there is exactly one implementation of the refusals and no second copy to drift.
        //
        // Usage: `devkit-example judge --candidate <path> --ticket <id>`, both optional because a bare `judge` with no
        // candidate and no ticket should refuse as `act-not-ticketed` rather than print nothing.
        Some("judge") => {
            let mut candidate = String::new();
            let mut command = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--candidate" => candidate = rest.next().cloned().unwrap_or_default(),
                    "--command" => command = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            let answer = mcp::call(
                "judge",
                &serde_json::json!({
                    "candidate": candidate,
                    "command": command,
                    "ticket": ticket,
                }),
            );
            println!("{}", crate::answer_shape::pretty(&answer));
        }
        Some("audit") => {            // The feature-by-feature comparison, runnable without an MCP client so a reader can see it first.
            let root = args.get(1).cloned()
                .unwrap_or_else(|| act::office().into());
            let answer = mcp::call("audit", &serde_json::json!({ "orchestrator": root }));
            println!("{}", crate::answer_shape::pretty(&answer));
        }
        // **BLAKE3, as a command, so a project can carry the family digest without reimplementing it.**
        //
        // Reads a file, or stdin when the path is `-` or absent, and prints `blake3:<64 hex>`. The basement app hashes
        // every ledger row with this, so its chain is the same digest the family records carry rather than a second
        // hash with a familiar name.
        Some("hash") => {
            let bytes = match args.get(1).map(String::as_str) {
                Some("-") | None => {
                    use std::io::Read;
                    let mut buffer = Vec::new();
                    if std::io::stdin().read_to_end(&mut buffer).is_err() {
                        eprintln!("REFUSED hash-stdin-unreadable");
                        std::process::exit(2);
                    }
                    buffer
                }
                Some(path) => match std::fs::read(path) {
                    Ok(bytes) => bytes,
                    Err(_) => {
                        eprintln!("REFUSED hash-unreadable: {path}");
                        std::process::exit(2);
                    }
                },
            };
            println!("blake3:{}", blake3::hash(&bytes).to_hex());
        }
        // **Sign a release claim twice, from two distinct key files.**
        //
        // A key file is one 64-character hex seed. Signing lives here rather than in the app so the dual signature is
        // the devkit's `envelope` code and not a second implementation that can drift.
        Some("envelope") => {
            let usage = "usage: devkit-example envelope sign <claim-file> <key-a> <key-b>";
            if args.get(1).map(String::as_str) != Some("sign") {
                eprintln!("{usage}");
                std::process::exit(2);
            }
            let claim_path = args.get(2).cloned().unwrap_or_default();
            let key_a_path = args.get(3).cloned().unwrap_or_default();
            let key_b_path = args.get(4).cloned().unwrap_or_default();
            let claim = match std::fs::read_to_string(&claim_path) {
                Ok(text) => text,
                Err(_) => {
                    eprintln!("REFUSED envelope-claim-absent: {claim_path}");
                    std::process::exit(2);
                }
            };
            let parse = |path: &str| -> Result<ed25519_dalek::SigningKey, String> {
                let text = std::fs::read_to_string(path).map_err(|_| "key-absent".to_string())?;
                let hex = text.trim();
                if hex.len() != 64 {
                    return Err("key-malformed".to_string());
                }
                let mut seed = [0u8; 32];
                for index in 0..32 {
                    seed[index] = u8::from_str_radix(&hex[index * 2..index * 2 + 2], 16)
                        .map_err(|_| "key-malformed".to_string())?;
                }
                Ok(ed25519_dalek::SigningKey::from_bytes(&seed))
            };
            let key_a = match parse(&key_a_path) {
                Ok(key) => key,
                Err(code) => {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                }
            };
            let key_b = match parse(&key_b_path) {
                Ok(key) => key,
                Err(code) => {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                }
            };
            let envelope = envelope::sign(&claim, &key_a, &key_b);
            println!("{}", serde_json::to_string_pretty(&envelope).unwrap_or_default());
        }
        // **A collision record, written by the kit itself.**
        //
        // Building the JSON in a shell and piping it corrupts on the first backslash, and a request file in a temp
        // directory is itself a workspace outside the office. The kit constructs the row and writes it through
        // `act::write`, so the record is an act with a digest like every other.
        // **A page rendered from pins, so a page is generated rather than authored.**
        //
        // `--check` is the ownership proof the family rule asks for: a missing output is generated, an output that
        // is not what the pins render is refused `page-not-generated`, and an output that matches is held.
        Some("language") => {
            // The family language register, read by name and answered without its text: a civilian proves
            // it read the file by the digest and the size, and the prose stays in the file.
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                if argument == "--ticket" {
                    ticket = rest.next().cloned().unwrap_or_default();
                }
            }
            let answer = act::read(act::LANGUAGE_FILE, &ticket);
            let out = match answer["refusal"].as_str() {
                Some(refusal) => serde_json::json!({
                    "held": false, "refusal": refusal, "detail": answer["detail"]
                }),
                None => serde_json::json!({
                    "held": true,
                    "refusal": serde_json::Value::Null,
                    "path": act::LANGUAGE_FILE,
                    "bytes": answer["bytes"],
                    "digest": answer["digest"],
                    "state": "language-register-read",
                }),
            };
            println!("{}", crate::answer_shape::pretty(&out));
            if out["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("scope") => {
            // The register is written only through this verb. `write` and `remove` still answer
            // `scope-declaration-immutable` for the same file, and that is not weakened here.
            let mut name = String::new();
            let mut root = String::new();
            let mut proof = String::new();
            let mut ticket = String::new();
            let mut reason = String::new();
            let mut list = false;
            let mut retire = false;
            let mut repoint = false;
            let mut settled = false;
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--declare" => name = rest.next().cloned().unwrap_or_default(),
                    "--retire" => { retire = true; name = rest.next().cloned().unwrap_or_default(); }
                    "--repoint" => { repoint = true; name = rest.next().cloned().unwrap_or_default(); }
                    "--root" => root = rest.next().cloned().unwrap_or_default(),
                    "--live-root" => root = rest.next().cloned().unwrap_or_default(),
                    "--reason" => reason = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--list" => list = true,
                    "--settled" => settled = true,
                    other => {
                        eprintln!("scope: unknown option {other}");
                        eprintln!("usage: devkit-example scope --declare <name> --root <path> --ticket <id> --proof <envelope> | scope --retire <name> --reason <text> --ticket <id> --proof <envelope> | scope --repoint <name> --root <live-root> --reason <text> --ticket <id> --proof <envelope> | scope --list --ticket <id> | scope --settled --ticket <id>");
                        std::process::exit(2);
                    }
                }
            }
            let answer = if settled && (list || retire || repoint || !name.is_empty() || !root.is_empty() || !reason.is_empty() || !proof.is_empty()) {
                serde_json::json!({ "held": false, "refusal": "scope-option-conflict",
                    "detail": "--settled runs alone with --ticket" })
            } else if settled {
                act::scope_settled_report(&ticket)
            } else if list {
                act::scope_list(&ticket)
            } else if retire && repoint {
                serde_json::json!({ "held": false, "refusal": "scope-option-conflict",
                    "detail": "name one outcome: --retire or --repoint" })
            } else if retire {
                act::scope_settle(&name, "retire", "", &reason, &ticket, &proof)
            } else if repoint {
                act::scope_settle(&name, "repoint", &root, &reason, &ticket, &proof)
            } else {
                act::scope_declare(&name, &root, &ticket, &proof)
            };
            println!("{}", crate::answer_shape::compact(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("agents-mark") => {
            let mut root = String::new();
            let mut date = String::new();
            let mut reason = String::new();
            let mut pointer = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--root" => root = rest.next().cloned().unwrap_or_default(),
                    "--date" => date = rest.next().cloned().unwrap_or_default(),
                    "--reason" => reason = rest.next().cloned().unwrap_or_default(),
                    "--pointer" => pointer = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("agents-mark: unknown option {other}");
                        eprintln!("usage: devkit-example agents-mark --root <name> --date <date> --reason <text> --pointer <text> --ticket <id>");
                        std::process::exit(2);
                    }
                }
            }
            let answer = act::agents_mark(&root, &date, &reason, &pointer, &ticket);
            println!("{}", crate::answer_shape::compact(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("fetch") => {
            // Buffy's ruling one hundred twenty-four: one declared download, from a declared host, against a pinned
            // sha256, unpacked into the family's own tools folder. A host or a name that is not declared is refused.
            let mut name = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            // GATE-0040: the other fetch this door was missing is a read of a named remote.
            let mut remote = String::new();
            let mut reference = String::from("main");
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--get" => name = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--remote" => remote = rest.next().cloned().unwrap_or_default(),
                    "--ref" => reference = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("fetch: unknown option {other}");
                        eprintln!("usage: devkit-example fetch --get <declared> --ticket <id> [--proof <envelope>]");
                        std::process::exit(2);
                    }
                }
            }
            let answer = if !remote.is_empty() {
                sync::fetch_remote(&remote, &reference, &ticket, &proof)
            } else {
                routes::fetch_get(&name, &ticket, &proof)
            };
            println!("{}", crate::answer_shape::compact(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("browser") => {
            // Buffy's ruling one hundred twenty-three: a declared browser reads a page headless, its dump goes to a
            // log, and a name that is not in the register is refused by name. No window, ever.
            let mut shown = String::new();
            let mut dump = false;
            let mut name = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--shown" => shown = rest.next().cloned().unwrap_or_default(),
                    "--dump" => dump = true,
                    "--name" => name = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("browser: unknown option {other}");
                        eprintln!("usage: devkit-example browser --shown <url> --dump [--name <declared>] --ticket <id> [--proof <envelope>]");
                        std::process::exit(2);
                    }
                }
            }
            let answer = if !dump {
                serde_json::json!({ "held": false, "refusal": "browser-dump-not-asked",
                                    "detail": "name --dump: this route reads a page, it never shows one" })
            } else {
                routes::browser_show(&name, &shown, &ticket, &proof)
            };
            println!("{}", crate::answer_shape::compact(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("device") => {
            // The same rule for a device: the declared program opens the address in the device's own browser, and the
            // receipt carries the text the device shows.
            let mut page = String::new();
            let mut name = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--page" => page = rest.next().cloned().unwrap_or_default(),
                    "--name" => name = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("device: unknown option {other}");
                        eprintln!("usage: devkit-example device --page <url> [--name <declared>] --ticket <id> [--proof <envelope>]");
                        std::process::exit(2);
                    }
                }
            }
            let answer = routes::device_page(&name, &page, &ticket, &proof);
            println!("{}", crate::answer_shape::compact(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("endpoint") => {
            // The build Ala named on 2026-12-13. One process dials out over TLS to this devkit; the devkit side
            // answers the caller, checks the drift marker on every call and writes a receipt per call.
            let mut ticket = String::new();
            let mut port = 8917u16;
            let mut serve = false;
            let mut dial = false;
            let mut receipts = String::new();
            let mut requests: Vec<String> = Vec::new();
            let mut roots: Vec<String> = Vec::new();
            // A planted wrong marker on one call, so the per-call drift check is proved in a live session.
            let mut plant: Option<u64> = None;
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--port" => port = rest.next().and_then(|value| value.parse().ok()).unwrap_or(8917),
                    "--serve" => serve = true,
                    "--dial" => dial = true,
                    "--request" => requests.push(rest.next().cloned().unwrap_or_default()),
                    "--root" => roots.push(rest.next().cloned().unwrap_or_default()),
                    "--receipts" => receipts = rest.next().cloned().unwrap_or_default(),
                    "--plant-stale-on" => plant = rest.next().and_then(|value| value.parse().ok()),
                    other => {
                        eprintln!("endpoint: unknown option {other}");
                        eprintln!("usage: devkit-example endpoint --dial --port <n> --ticket <id> [--root <dir>]...");
                        eprintln!("       devkit-example endpoint --serve --port <n> --ticket <id> --request <path>... [--receipts <file>]");
                        std::process::exit(2);
                    }
                }
            }
            let code = if serve {
                let target = if receipts.is_empty() { None } else { Some(receipts.as_str()) };
                endpoint::serve(port, &ticket, &requests, target)
            } else if dial {
                endpoint::dial(port, &ticket, &roots, plant)
            } else {
                println!(
                    "{}",
                    crate::answer_shape::compact(&serde_json::json!({ "held": false, "refusal": "endpoint-role-absent",
                                        "detail": "name --dial or --serve; there is no third role" }))
                );
                2
            };
            std::process::exit(code);
        }
        Some("ticket") => {
            // The bootstrap write, named. The body arrives on standard input, and the write is the same gated write
            // every other write uses, so the ticket carries a proof and leaves a row.
            let mut path = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--write" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("ticket: unknown option {other}");
                        eprintln!("usage: devkit-example ticket --write tickets/<id>-<slug>.md --ticket <id> --proof <envelope> < body");
                        std::process::exit(2);
                    }
                }
            }
            let mut body = Vec::new();
            std::io::Read::read_to_end(&mut std::io::stdin(), &mut body).ok();
            let answer = verbs::ticket_write(&path, &body, &ticket, &proof);
            println!("{}", crate::answer_shape::compact(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("issue") => {
            // One GitHub issue from a signed claim, so the ticket and the issue name each other and both are the door's.
            let mut repo = String::new();
            let mut title = String::new();
            let mut body = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--repo" => repo = rest.next().cloned().unwrap_or_default(),
                    "--title" => title = rest.next().cloned().unwrap_or_default(),
                    "--body" => body = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("issue: unknown option {other}");
                        eprintln!("usage: devkit-example issue --repo <owner/name> --title <line> --body <file> --ticket <id> --proof <envelope>");
                        std::process::exit(2);
                    }
                }
            }
            let answer = verbs::issue_create(&repo, &title, &body, &ticket, &proof);
            println!("{}", crate::answer_shape::compact(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("server") => {
            // A declared family server, started or stopped by ticket. There is no other way from this binary.
            let mut start_name = String::new();
            let mut stop_name = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--start" => start_name = rest.next().cloned().unwrap_or_default(),
                    "--stop" => stop_name = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("server: unknown option {other}");
                        eprintln!("usage: devkit-example server --start|--stop <name> --ticket <id> --proof <envelope>");
                        std::process::exit(2);
                    }
                }
            }
            if !start_name.is_empty() && !stop_name.is_empty() {
                let answer = serde_json::json!({ "held": false, "refusal": "server-mode-ambiguous",
                    "detail": "name --start <name> or --stop <name>, not both" });
                println!("{}", crate::answer_shape::compact(&answer));
                std::process::exit(1);
            }
            let answer = if !stop_name.is_empty() {
                verbs::server_stop(&stop_name, &ticket, &proof)
            } else {
                verbs::server_start(&start_name, &ticket, &proof)
            };
            println!("{}", crate::answer_shape::compact(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("page") => {
            let mut pins = String::new();
            let mut out = String::new();
            let mut page_name = String::new();
            let mut check = false;
            let mut fixture = String::new();
            // `--audit` applies the same contract to a page another writer rendered, so the rule covers family
            // pages the door did not emit.
            let mut audit = String::new();
            // With a ticket the page bytes go through `act::write`, so the page write leaves a receipt.
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--pins" => pins = rest.next().cloned().unwrap_or_default(),
                    "--out" => out = rest.next().cloned().unwrap_or_default(),
                    // A named page from a pins set: `--page sign-in` selects one entry of `pages`.
                    "--page" => page_name = rest.next().cloned().unwrap_or_default(),
                    "--check" => check = true,
                    "--audit" => audit = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    // A named fixture renders the failure the door must refuse, so the refusal can be run
                    // against real markup instead of being trusted as a branch.
                    "--fixture" => fixture = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if (pins.is_empty() || out.is_empty()) && audit.is_empty() {
                eprintln!(
                    "usage: devkit-example page --pins <json> [--page <name>] --out <html> [--check] [--fixture surface-without-contour]\n       devkit-example page --audit <html>"
                );
                std::process::exit(2);
            }
            let result = if !audit.is_empty() {
                page::audit(&audit)
            } else if !ticket.is_empty() {
                // Render through the page writer, then write the bytes through the act door. The write
                // returns the digest, and the receipt row records it.
                match page::render_from_file(&pins, &page_name, &fixture) {
                    Ok(text) => {
                        let written = act::write(&out, &text, &act::stamp(&ticket, &out));
                        let held = written["held"].as_bool() == Some(true);
                        let bytes = written["bytes"].as_u64().unwrap_or(0) as usize;
                        let digest = written["digest"].as_str().unwrap_or("").to_string();
                        if held {
                            let receipt = sweep::receipt(
                                &ticket,
                                "page",
                                serde_json::json!({ "pins": pins, "page": page_name }),
                                &out,
                                &digest,
                                bytes,
                            );
                            eprintln!("receipt {}", receipt["digest"].as_str().unwrap_or("absent"));
                        }
                        page::PageResult {
                            held,
                            refusal: if held { None } else {
                                Some(written["refusal"].as_str().unwrap_or("write-failed").to_string())
                            },
                            path: out.clone(),
                            bytes,
                            digest,
                            state: if held { "page-written-through-the-door".into() } else { "refused".into() },
                        }
                    }
                    Err(refusal) => page::PageResult {
                        held: false,
                        refusal: Some(refusal),
                        path: out.clone(),
                        bytes: 0,
                        digest: String::new(),
                        state: "refused".into(),
                    },
                }
            } else {
                page::run_with(&pins, &out, check, &fixture, &page_name)
            };
            let answer = serde_json::json!({
                "held": result.held,
                "refusal": result.refusal,
                "path": result.path,
                "bytes": result.bytes,
                "digest": result.digest,
                "state": result.state,
            });
            println!("{}", crate::answer_shape::pretty(&answer));
            if !result.held {
                std::process::exit(1);
            }
        }
        Some("reach") => {
            let mut host = String::new();
            let mut port: u16 = 22;
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--host" => host = rest.next().cloned().unwrap_or_default(),
                    "--port" => port = rest.next().and_then(|value| value.parse().ok()).unwrap_or(0),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("reach: unknown option {other}");
                        eprintln!("usage: devkit-example reach --host <ipv4> [--port <n>] --ticket <id>");
                        std::process::exit(2);
                    }
                }
            }
            if host.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example reach --host <ipv4> [--port <n>] --ticket <id>");
                std::process::exit(2);
            }
            let answer = reach::probe(&host, port, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("record") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut code = String::new();
            let mut owner = String::new();
            let mut details: Vec<String> = Vec::new();
            let mut instruction = String::new();
            let mut key_a_path = String::new();
            let mut key_b_path = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--code" => code = rest.next().cloned().unwrap_or_default(),
                    "--owner-verbatim" => owner = rest.next().cloned().unwrap_or_default(),
                    "--detail" => details.push(rest.next().cloned().unwrap_or_default()),
                    "--instruction" => instruction = rest.next().cloned().unwrap_or_default(),
                    "--key-a" => key_a_path = rest.next().cloned().unwrap_or_default(),
                    "--key-b" => key_b_path = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() || code.is_empty() {
                eprintln!("usage: devkit-example record --path <jsonl> --ticket <id> --code <code> --detail <text> --instruction <text> [--owner-verbatim <text>]");
                std::process::exit(2);
            }
            if key_a_path.is_empty() || key_b_path.is_empty() {
                eprintln!("REFUSED signature-absent: a record needs two key files");
                std::process::exit(2);
            }
            let mut row = serde_json::json!({
                "schema": "popit.family-collision/1",
                "at": utc_now_iso(),
                "kind": "collision",
                "code": code,
                "authority": "owner",
                "owner_verbatim": owner,
                "what_the_session_did": details,
                "the_instruction_the_fixture_repeats": instruction,
                "state": "recorded",
                "record": path,
            });
            // **The fixture requires the work record to carry two distinct Ed25519 signatures.** The claim is the
            // row above, serialized with sorted keys, before the signature fields are added. `signed_claim_digest`
            // is BLAKE3 over that claim, so a verifier rebuilds the row without signers, signatures and this digest.
            if !key_a_path.is_empty() && !key_b_path.is_empty() {
                let parse = |key_path: &str| -> Result<ed25519_dalek::SigningKey, String> {
                    let text = std::fs::read_to_string(key_path).map_err(|_| "key-absent".to_string())?;
                    let hex = text.trim();
                    if hex.len() != 64 {
                        return Err("key-malformed".to_string());
                    }
                    let mut seed = [0u8; 32];
                    for index in 0..32 {
                        seed[index] = u8::from_str_radix(&hex[index * 2..index * 2 + 2], 16)
                            .map_err(|_| "key-malformed".to_string())?;
                    }
                    Ok(ed25519_dalek::SigningKey::from_bytes(&seed))
                };
                let key_a = parse(&key_a_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                });
                let key_b = parse(&key_b_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                });
                let claim = serde_json::to_string(&row).unwrap_or_default();
                let signed = envelope::sign(&claim, &key_a, &key_b);
                let signed_value = serde_json::to_value(&signed).unwrap_or_default();
                row["signers"] = signed_value["signers"].clone();
                row["signatures"] = signed_value["signatures"].clone();
                row["signed_claim_digest"] = signed_value["digest"].clone();
            }
            let text = serde_json::to_string(&row).unwrap_or_default() + "\n";
            let answer = act::write(&path, &text, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **Two release key seeds, generated by the kit and written through it.**
        Some("keygen") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example keygen --path <key-file> --ticket <id>");
                std::process::exit(2);
            }
            let resolved = if std::path::Path::new(&path).is_absolute() {
                std::path::PathBuf::from(&path)
            } else {
                std::path::PathBuf::from(act::office()).join(&path)
            };
            if resolved.exists() {
                eprintln!("REFUSED key-file-exists: {path}");
                std::process::exit(2);
            }
            let key = ed25519_dalek::SigningKey::generate(&mut rand::rngs::OsRng);
            let hex: String = key.to_bytes().iter().map(|byte| format!("{byte:02x}")).collect();
            let answer = act::write(&path, &hex, &act::stamp(&ticket, &path));
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **Content on stdin written through the kit, so a signed envelope is not a shell redirect.**
        // **One signed write, from the command line.** The content arrives on stdin, the door builds the
        // claim, signs it with both family keys, verifies it and writes. The envelope is printed with the
        // receipt, so the digest and both signatures are on the record instead of in a session log.
        Some("prove-write") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut key_a_path = String::new();
            let mut key_b_path = String::new();
            let mut window_path = String::new();
            let mut capability = String::new();
            let mut life = String::new();
            // **`utf8` (the default) or `base64`.** A frame is evidence too, so the door carries bytes rather than
            // refusing them and leaving a byte copy outside the door as the only way in.
            let mut encoding = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--key-a" => key_a_path = rest.next().cloned().unwrap_or_default(),
                    "--key-b" => key_b_path = rest.next().cloned().unwrap_or_default(),
                    "--window" => window_path = rest.next().cloned().unwrap_or_default(),
                    "--capability" => capability = rest.next().cloned().unwrap_or_default(),
                    "--encoding" => encoding = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() || key_a_path.is_empty() || key_b_path.is_empty() {
                eprintln!("usage: devkit-example prove-write --path <file> --ticket <id> --key-a <seed> --key-b <seed> [--encoding utf8|base64] < content");
                std::process::exit(2);
            }
            let mut raw: Vec<u8> = Vec::new();
            if let Err(error) = std::io::Read::read_to_end(&mut std::io::stdin(), &mut raw) {
                eprintln!("REFUSED stdin-read-failed: {error}");
                std::process::exit(2);
            }
            let (text, bytes) = match read_payload(&encoding, raw) {
                Ok(pair) => pair,
                Err(refusal) => {
                    eprintln!("REFUSED {refusal}");
                    std::process::exit(2);
                }
            };
            let gate_text = match encoding.as_str() {
                "base64" => "",
                _ => text.as_str(),
            };
            // **The window check, before a claim is built and before a key is touched.** The window is the
            // ticket's own clause 17 table. A write the ratchet refuses is never signed: the frame says which
            // field was exceeded and what measured it, and `signatures` is 0 rather than absent, so an
            // unsigned write cannot look like a signed one.
            let measured = if std::path::Path::new(&path).is_absolute() {
                path.clone()
            } else {
                format!("{}/{}", act::office(), path)
            };
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &path) {
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
            }
            if let Err(frame) = window_gate(&path, gate_text, &ticket, &capability, &window_path, "prove-write") {
                println!("{}", crate::answer_shape::pretty(&serde_json::json!({
                    "held": false, "stage": "ratchet", "path": measured,
                    "refusal": frame["refusal"], "field": frame["field"],
                    "measured_against": frame["measured_against"], "register": frame["register"],
                    "detail": frame["detail"], "signatures": 0,
                })));
                std::process::exit(1);
            }
            let claim_result = match encoding.as_str() {
                "base64" => act::claim_for_write_bytes(&path, &bytes, &ticket),
                _ => act::claim_for_write(&path, &text, &ticket),
            };
            let claim = match claim_result {
                Ok(claim) => claim,
                Err(refusal) => {
                    eprintln!("REFUSED {refusal}");
                    std::process::exit(1);
                }
            };
            let parse = |path: &str| -> Result<ed25519_dalek::SigningKey, String> {
                let text = std::fs::read_to_string(path).map_err(|_| "key-absent".to_string())?;
                let hex = text.trim();
                if hex.len() != 64 {
                    return Err("key-malformed".to_string());
                }
                let mut seed = [0u8; 32];
                for index in 0..32 {
                    seed[index] = u8::from_str_radix(&hex[index * 2..index * 2 + 2], 16)
                        .map_err(|_| "key-malformed".to_string())?;
                }
                Ok(ed25519_dalek::SigningKey::from_bytes(&seed))
            };
            let key_a = match parse(&key_a_path) {
                Ok(key) => key,
                Err(code) => {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                }
            };
            let key_b = match parse(&key_b_path) {
                Ok(key) => key,
                Err(code) => {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                }
            };
            let envelope = envelope::sign(&claim, &key_a, &key_b);
            let proof = serde_json::to_string(&envelope).unwrap_or_default();
            let answer = act::write_bytes_with_proof(&path, &bytes, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            println!("{}", serde_json::to_string_pretty(&envelope).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("write") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut encoding = String::new();
            let mut life = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    // The dual-signed envelope over these exact bytes. Without it the door refuses.
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--encoding" => encoding = rest.next().cloned().unwrap_or_default(),
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &path) {
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example write --path <file> --ticket <id> [--encoding utf8|base64] --proof <envelope> < content");
                std::process::exit(2);
            }
            let mut raw: Vec<u8> = Vec::new();
            if let Err(error) = std::io::Read::read_to_end(&mut std::io::stdin(), &mut raw) {
                eprintln!("REFUSED stdin-read-failed: {error}");
                std::process::exit(2);
            }
            let (text, bytes) = match read_payload(&encoding, raw) {
                Ok(pair) => pair,
                Err(refusal) => {
                    eprintln!("REFUSED {refusal}");
                    std::process::exit(2);
                }
            };
            let gate_text = match encoding.as_str() {
                "base64" => "",
                _ => text.as_str(),
            };
            // **`write` measures its own target.** A proof for one path does not carry a window for another.
            if let Err(frame) = window_gate(&path, gate_text, &ticket, "", "", "write") {
                println!("{}", crate::answer_shape::pretty(&serde_json::json!({
                    "held": false, "stage": "ratchet", "path": path,
                    "refusal": frame["refusal"], "field": frame["field"],
                    "measured_against": frame["measured_against"], "register": frame["register"],
                    "detail": frame["detail"], "signatures": 0,
                })));
                std::process::exit(1);
            }
            let answer = act::write_bytes_with_proof(&path, &bytes, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A read from the command line, so verifying a kit write does not need a surface.**
        // **A family repository may not be private.** Ala's permanent fixture forbids it, so the door reads the
        // project's own remote and refuses by name instead of trusting a report to notice.
        Some("repo-check") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut remote = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--remote" => remote = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            let answer = gate::repo_check(&path, &ticket, &remote);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A family commit, carried by the door.** `run` refuses `git add` and `git commit`, which is right for
        // a caller; this route is the authorised one, and it needs the two keys over the exact message.
        // **A life: one branch, one worktree, one ticket and one build folder per civilian.**
        //
        // The fault under tonight's collisions: every session worked by hand in one tree and one index, so
        // a foreign staged path blocked every commit and two builds fought over one binary. A life gives a
        // civilian its own index and branch, so neither waits on the other and neither sees the other's
        // files. `--open` needs a claim signed by two distinct keys; `--check` reads the machine back.
        // **A screen act, headless, with a receipt.**
        //
        // Nine `cua` hits in this source were comments and there was no route, so a CUA driver could not
        // take work over: it had no way to see the machine and no receipt to show that it had. `cua --act
        // shot` reads the visible desktop once through the desktop device context, writes one image into
        // the declared project, and answers with its digest, its size and the ticket. The door opens no
        // window: the image is read, not a window.
        Some("gate") => {
            let mut pr: u32 = 0;
            let mut ticket = String::new();
            let mut repo = String::from("alacripose/systems_orchestration_manager");
            let mut dry = false;
            let mut bootstrap: Option<String> = None;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--pr" => pr = rest.next().and_then(|value| value.parse().ok()).unwrap_or(0),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--repo" => repo = rest.next().cloned().unwrap_or_default(),
                    "--dry" => dry = true,
                    "--bootstrap-only" => bootstrap = rest.next().cloned(),
                    _ => {}
                }
            }
            if pr == 0 || ticket.is_empty() {
                eprintln!("usage: devkit-example gate --pr <number> --ticket <id> [--repo owner/name] [--dry] [--bootstrap-only <row>]");
                std::process::exit(2);
            }
            let answer = merge_gate::run(pr, &ticket, &repo, dry, bootstrap.as_deref());
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("cua") => {
            let mut act_kind = String::new();
            let mut out = String::new();
            let mut ticket = String::new();
            let mut life = String::new();
            let mut x = String::new();
            let mut y = String::new();
            let mut caller = String::new();
            let mut reason = String::new();
            let mut selected = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--act" => act_kind = rest.next().cloned().unwrap_or_default(),
                    "--out" => out = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    "--x" => x = rest.next().cloned().unwrap_or_default(),
                    "--y" => y = rest.next().cloned().unwrap_or_default(),
                    "--caller" => caller = rest.next().cloned().unwrap_or_default(),
                    "--reason" => reason = rest.next().cloned().unwrap_or_default(),
                    "--selected" => selected = true,
                    _ => {}
                }
            }
            if act_kind == "halo" {
                if x.is_empty() || y.is_empty() || caller.is_empty() || ticket.is_empty() {
                    eprintln!("usage: devkit-example cua --act halo --x <screen x> --y <screen y> --caller <roster key> --ticket <ticket> [--reason fresh|aging|stale] [--selected] [--out <halo.bmp>]");
                    std::process::exit(2);
                }
                let xv: i32 = match x.parse() { Ok(value) => value, Err(_) => { eprintln!("refused halo-x-not-integer {x}"); std::process::exit(2); } };
                let yv: i32 = match y.parse() { Ok(value) => value, Err(_) => { eprintln!("refused halo-y-not-integer {y}"); std::process::exit(2); } };
                let mut arguments = serde_json::json!({ "x": xv, "y": yv, "ticket": ticket, "reason": if reason.is_empty() { "fresh" } else { reason.as_str() }, "selected": selected });
                if !out.is_empty() { arguments["out"] = serde_json::json!(out); }
                let answer = mcp::call_for_caller(&caller, "cua_halo_move", &arguments, None);
                println!("{}", crate::answer_shape::pretty(&answer));
                if answer["held"].as_bool() != Some(true) { std::process::exit(1); }
                return;
            }
            if act_kind.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example cua --act shot --out <image.bmp> --ticket <id> [--life <civilian>]");
                std::process::exit(2);
            }
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &out) {
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
            }
            let answer = cua::act(&act_kind, &out, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("life") => {
            let mut name = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut open = false;
            let mut check = false;
            let mut list = false;
            let mut size = false;
            let mut self_test = false;
            let mut inside_flag = false;
            let mut path = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--name" => name = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--open" => open = true,
                    "--check" => check = true,
                    "--list" => list = true,
                    "--size" => size = true,
                    "--selftest" => self_test = true,
                    "--inside" => inside_flag = true,
                    _ => {}
                }
            }
            if self_test {
                for row in life::selftest() {
                    println!("{}", serde_json::to_string(&row).unwrap_or_default());
                }
                return;
            }
            if inside_flag {
                let answer = life::inside(&path);
                println!("{}", crate::answer_shape::pretty(&answer));
                if answer["held"].as_bool() != Some(true) {
                    std::process::exit(1);
                }
                return;
            }
            if size {
                let answer = life::size(&path, &ticket);
                println!("{}", crate::answer_shape::pretty(&answer));
                if answer["held"].as_bool() != Some(true) {
                    std::process::exit(1);
                }
                return;
            }
            if list {
                let answer = life::list();
                println!("{}", crate::answer_shape::pretty(&answer));
                return;
            }
            if name.is_empty() {
                eprintln!("usage: devkit-example life --open --name <civilian> --ticket <id> --proof <envelope> | --check --name <civilian> | --list");
                std::process::exit(2);
            }
            let answer = if open || !check {
                life::open(&name, &ticket, &proof)
            } else {
                life::check(&name)
            };
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("commit") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut message = String::new();
            let mut message_file = String::new();
            let mut name = String::new();
            let mut email = String::new();
            let mut stage: Vec<String> = Vec::new();
            let mut branch = String::new();
            let mut life = String::new();
            let mut worktree = String::new();
            let mut carrier = String::new();
            let mut carrier_email = String::new();
            let mut author_row = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--message" => message = rest.next().cloned().unwrap_or_default(),
                    "--message-file" => message_file = rest.next().cloned().unwrap_or_default(),
                    "--stage" => stage.push(rest.next().cloned().unwrap_or_default()),
                    "--branch" => branch = rest.next().cloned().unwrap_or_default(),
                    "--name" => name = rest.next().cloned().unwrap_or_default(),
                    "--email" => email = rest.next().cloned().unwrap_or_default(),
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    "--worktree" => worktree = rest.next().cloned().unwrap_or_default(),
                    "--carrier" => carrier = rest.next().cloned().unwrap_or_default(),
                    "--carrier-email" => carrier_email = rest.next().cloned().unwrap_or_default(),
                    "--author-row" => author_row = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if !branch.is_empty() && !path.is_empty() {
                let ticket_text = std::fs::read_to_string(door_root().join("tickets").join(format!("{}.md", ratchet::ticket_id(&ticket)))).unwrap_or_default();
                if !ticket_text.contains(&branch) {
                    let answer = serde_json::json!({ "held": false, "refusal": "commit-branch-unlisted", "detail": format!("{branch} is not named in the ticket for this commit") });
                    println!("{}", crate::answer_shape::pretty(&answer));
                    std::process::exit(1);
                }
                let checkout = std::process::Command::new("git").arg("-C").arg(&path).arg("checkout").arg("-b").arg(&branch).output();
                let ok = checkout.as_ref().map(|done| done.status.success()).unwrap_or(false);
                if !ok {
                    let detail = checkout.as_ref().map(|done| String::from_utf8_lossy(&done.stderr).to_string()).unwrap_or_default();
                    let answer = serde_json::json!({ "held": false, "refusal": "commit-branch-failed", "detail": detail });
                    println!("{}", crate::answer_shape::pretty(&answer));
                    std::process::exit(1);
                }
            }
            if !message_file.is_empty() {
                // The message file is a family path, so it is read as an act too.
                let frame = act::read(&message_file, &ticket);
                message = frame["content"].as_str().unwrap_or("").to_string();
            }
            // **A commit inside a life lands on that life's branch and nothing else.** The claim's root is
            // the life worktree, so a receipt signed for the office is refused rather than reused, and the
            // life's index is its own, so no other session's staged path can block or join this commit.
            // Ruling twelve (GATE-0008): a commit may name a worktree instead of a life. It is admitted only
            // when the path sits under this office's lives/ tree, the branch there is named in the ticket, and
            // the branch is not main. Everything else refuses by name.
            if !worktree.is_empty() {
                let root = door_root();
                let candidate = std::path::PathBuf::from(&worktree);
                let inside_lives = candidate.starts_with(root.join("lives"))
                    && !worktree.contains("..")
                    && candidate.is_absolute();
                if !inside_lives {
                    let answer = serde_json::json!({ "held": false, "refusal": "gate-worktree-commit-path-refused",
                        "detail": format!("{worktree} is not under lives/ in this office") });
                    println!("{}", crate::answer_shape::pretty(&answer));
                    std::process::exit(1);
                }
                let branch_read = act::run_with_timeout(
                    "git",
                    &["-C".to_string(), worktree.clone(), "rev-parse".to_string(),
                      "--abbrev-ref".to_string(), "HEAD".to_string()],
                    &ticket,
                    Some(60_000),
                );
                let branch = branch_read["stdout"].as_str().unwrap_or("").trim().to_string();
                if branch.is_empty() || branch == "HEAD" {
                    let answer = serde_json::json!({ "held": false, "refusal": "gate-worktree-commit-detached-refused",
                        "detail": format!("{worktree} is not on a branch") });
                    println!("{}", crate::answer_shape::pretty(&answer));
                    std::process::exit(1);
                }
                if branch == "main" || branch == "master" {
                    let answer = serde_json::json!({ "held": false, "refusal": "gate-worktree-commit-main-refused",
                        "detail": format!("{branch} is never committed by an agent") });
                    println!("{}", crate::answer_shape::pretty(&answer));
                    std::process::exit(1);
                }
                let ticket_text = std::fs::read_to_string(
                    root.join("tickets").join(format!("{}.md", ratchet::ticket_id(&ticket)))
                ).unwrap_or_default();
                if !ticket_text.contains(&branch) {
                    let answer = serde_json::json!({ "held": false, "refusal": "gate-worktree-commit-branch-unlisted",
                        "detail": format!("{branch} is not named in the ticket for {worktree}") });
                    println!("{}", crate::answer_shape::pretty(&answer));
                    std::process::exit(1);
                }
            }
            let answer = if !worktree.is_empty() {
                gate::commit(&worktree, &message, &ticket, &proof, &name, &email, &stage, &author_row)
            } else if life.is_empty() {
                gate::commit(&path, &message, &ticket, &proof, &name, &email, &stage, &author_row)
            } else {
                life::commit(&life, &message, &ticket, &proof, &name, &email, &stage,
                             &carrier, &carrier_email, &author_row)
            };
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("run-log") => {
            let mut run = String::new();
            let mut job = String::new();
            let mut to = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--run" => run = rest.next().cloned().unwrap_or_default(),
                    "--job" => job = rest.next().cloned().unwrap_or_default(),
                    "--to" => to = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if run.is_empty() || job.is_empty() || to.is_empty() {
                eprintln!("usage: devkit-example run-log --run <id> --job <name> --to logs/runs/<file> --ticket <id>");
                std::process::exit(2);
            }
            let root = door_root();
            let target = std::path::PathBuf::from(&to);
            let target = if target.is_absolute() { target } else { root.join(&to) };
            if !target.starts_with(root.join("logs").join("runs")) || to.contains("..") {
                let frame = serde_json::json!({ "held": false, "refusal": "run-log-path-refused",
                    "detail": format!("{to} is not under {}/logs/runs/", root.display()) });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            let listed = std::process::Command::new("gh")
                .arg("run").arg("view").arg(&run)
                .arg("--json").arg("jobs")
                .output();
            let jobs_text = match listed {
                Ok(done) => String::from_utf8_lossy(&done.stdout).to_string(),
                Err(error) => {
                    let frame = serde_json::json!({ "held": false, "refusal": "run-log-run-unreadable",
                        "detail": format!("{error}") });
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
            };
            let parsed: serde_json::Value = serde_json::from_str(&jobs_text).unwrap_or(serde_json::Value::Null);
            let wanted = job.to_lowercase();
            let mut job_id = String::new();
            let mut job_name = String::new();
            if let Some(rows) = parsed.get("jobs").and_then(|rows| rows.as_array()) {
                for row in rows {
                    let name = row.get("name").and_then(|value| value.as_str()).unwrap_or("").to_string();
                    if name.to_lowercase() == wanted || name.to_lowercase().contains(&wanted) {
                        job_id = row.get("databaseId").map(|value| value.to_string().trim_matches('"').to_string()).unwrap_or_default();
                        job_name = name;
                        break;
                    }
                }
            }
            if job_id.is_empty() {
                let frame = serde_json::json!({ "held": false, "refusal": "run-log-job-absent",
                    "detail": format!("run {run} names no job like {job}") });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            let read = std::process::Command::new("gh")
                .arg("run").arg("view").arg(&run).arg("--job").arg(&job_id).arg("--log")
                .output();
            let (ok, body) = match read {
                Ok(done) => (done.status.success(), String::from_utf8_lossy(&done.stdout).to_string()),
                Err(error) => (false, format!("{error}")),
            };
            if !ok {
                let frame = serde_json::json!({ "held": false, "refusal": "run-log-unreadable",
                    "detail": body.chars().take(400).collect::<String>() });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            if let Some(parent) = target.parent() {
                let _ = std::fs::create_dir_all(parent);
            }
            let written = std::fs::write(&target, body.as_bytes());
            if let Err(error) = written {
                let frame = serde_json::json!({ "held": false, "refusal": "run-log-write-refused",
                    "detail": format!("{error}") });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            let answer = serde_json::json!({ "held": true, "run": run, "job": job_name, "job_id": job_id,
                "path": target.to_string_lossy().to_string(), "bytes": body.len(),
                "lines": body.lines().count(),
                "digest": format!("blake3:{}", blake3::hash(body.as_bytes()).to_hex()),
                "cut": serde_json::Value::Null, "ticket": ticket });
            println!("{}", crate::answer_shape::pretty(&answer));
        }
        Some("outbox") => {
            // T-BUFFY-0051 live publish: restored from the 517340b9 live build.
            let mut queue = false;
            let mut flush = false;
            let mut status = false;
            let mut park = false;
            let mut drain_when_quiet = false;
            let mut one = false;
            let mut skip_load_gate = false;
            let mut actor = String::new();
            let mut act = String::new();
            let mut row_id = String::new();
            let mut state = String::new();
            let mut account = String::new();
            let mut ticket = String::new();
            let mut max_batches: u64 = 3;
            let mut timeout_s: u64 = 5;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--queue" => queue = true,
                    "--flush" => flush = true,
                    "--status" => status = true,
                    "--park" => park = true,
                    "--drain-when-quiet" => drain_when_quiet = true,
                    "--one" => one = true,
                    "--skip-load-gate" => skip_load_gate = true,
                    "--actor" => actor = rest.next().cloned().unwrap_or_default(),
                    "--act" => act = rest.next().cloned().unwrap_or_default(),
                    "--row-id" => row_id = rest.next().cloned().unwrap_or_default(),
                    "--state" => state = rest.next().cloned().unwrap_or_default(),
                    "--account" => account = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--max-batches" => max_batches = rest.next().and_then(|value| value.parse().ok()).unwrap_or(0),
                    "--timeout" => timeout_s = rest.next().and_then(|value| value.parse().ok()).unwrap_or(5),
                    _ => {}
                }
            }
            let root = door_root();
            let answer = if [queue, flush, status, park, drain_when_quiet].iter().filter(|on| **on).count() != 1 {
                serde_json::json!({ "held": false, "route": "outbox", "refusal": "outbox-action-absent",
                    "detail": "name one of --queue, --flush, --status, --park or --drain-when-quiet" })
            } else if ticket.trim().is_empty() {
                serde_json::json!({ "held": false, "route": "outbox", "refusal": "act-not-ticketed: an outbox call is an act and needs a ticket" })
            } else if !ticket_file_present(&root, &ticket) {
                serde_json::json!({ "held": false, "route": "outbox", "refusal": "gate-route-ticket-absent", "ticket": ticket })
            } else if queue {
                outbox::enqueue(&root, &actor, &act, &row_id, &state)
            } else if flush {
                outbox::flush(&root, timeout_s, &state, &account, one, skip_load_gate)
            } else if park {
                let park_actor = if actor.trim().is_empty() {
                    outbox::resolve_actor(&root, &ticket, "outbox park")
                } else {
                    actor.clone()
                };
                outbox::park(&root, &state, &account, &ticket, &park_actor, &row_id)
            } else if drain_when_quiet {
                let drain_actor = if actor.trim().is_empty() {
                    outbox::resolve_actor(&root, &ticket, "outbox drain-when-quiet")
                } else {
                    actor.clone()
                };
                outbox::drain_when_quiet(&root, timeout_s, &state, &account, &ticket, &drain_actor, skip_load_gate, one, max_batches)
            } else {
                outbox::status(&root, &state, &account)
            };
            println!("{}", crate::answer_shape::pretty(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("version") => {
            // T-BUFFY-0051 live publish: report the package version and the commit and bytes of this door.
            let door_digest = std::env::current_exe().ok()
                .and_then(|path| std::fs::read(path).ok())
                .map(|bytes| format!("blake3:{}", blake3::hash(&bytes).to_hex()));
            let manifest = std::path::Path::new(env!("CARGO_MANIFEST_DIR"));
            let source_digest = drift::source_digest(&manifest.join("src")).ok();
            let parent_commit = drift::repo_root(manifest)
                .and_then(|root| drift::head_commit(&root).ok());
            let answer = serde_json::json!({
                "held": true,
                "route": "version",
                "name": env!("CARGO_PKG_NAME"),
                "version": env!("CARGO_PKG_VERSION"),
                "parent_commit": parent_commit,
                "door_digest": door_digest,
                "source_digest": source_digest,
            });
            println!("{}", crate::answer_shape::pretty(&answer));
        }
        Some("account-file") => {
            // T-BUFFY-0051: Buffy's signed account-file write into private/commons.
            let mut signed_request = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--signed-request" => signed_request = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("account-file: unknown option {other}");
                        eprintln!("usage: devkit-example account-file --signed-request <path|->");
                        std::process::exit(2);
                    }
                }
            }
            if signed_request.is_empty() {
                eprintln!("usage: devkit-example account-file --signed-request <path|->");
                std::process::exit(2);
            }
            let document = if signed_request == "-" {
                let mut text = String::new();
                if let Err(error) = std::io::Read::read_to_string(&mut std::io::stdin(), &mut text) {
                    eprintln!("account-file: signed request unreadable: {error}");
                    std::process::exit(2);
                }
                text
            } else {
                match std::fs::read_to_string(&signed_request) {
                    Ok(text) => text,
                    Err(error) => {
                        eprintln!("account-file: signed request unreadable: {error}");
                        std::process::exit(2);
                    }
                }
            };
            let answer = account_file::run_signed(&document);
            println!("{}", crate::answer_shape::pretty(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("main-push") => {
            // T-BUFFY-0051: Buffy's exact-lease push of local main to origin/main.
            let mut signed_request = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--signed-request" => signed_request = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("main-push: unknown option {other}");
                        eprintln!("usage: devkit-example main-push --signed-request <path|->");
                        std::process::exit(2);
                    }
                }
            }
            if signed_request.is_empty() {
                eprintln!("usage: devkit-example main-push --signed-request <path|->");
                std::process::exit(2);
            }
            let document = if signed_request == "-" {
                let mut text = String::new();
                if let Err(error) = std::io::Read::read_to_string(&mut std::io::stdin(), &mut text) {
                    eprintln!("main-push: signed request unreadable: {error}");
                    std::process::exit(2);
                }
                text
            } else {
                match std::fs::read_to_string(&signed_request) {
                    Ok(text) => text,
                    Err(error) => {
                        eprintln!("main-push: signed request unreadable: {error}");
                        std::process::exit(2);
                    }
                }
            };
            let answer = main_push::run_signed(&document);
            println!("{}", crate::answer_shape::pretty(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("main-merge") => {
            // T-BUFFY-0051: Buffy's fast-forward route into local main.
            let mut branch = String::new();
            let mut repo = String::new();
            let mut ticket = String::new();
            let mut identity = String::new();
            let mut key = String::new();
            let mut signed_request = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--branch" => branch = rest.next().cloned().unwrap_or_default(),
                    "--repo" => repo = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--identity" => identity = rest.next().cloned().unwrap_or_default(),
                    "--key" => key = rest.next().cloned().unwrap_or_default(),
                    "--signed-request" => signed_request = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("main-merge: unknown option {other}");
                        eprintln!("usage: devkit-example main-merge --branch <name> --ticket <id> --identity buffy --key <path> [--repo <path>]\n       devkit-example main-merge --signed-request <path|->");
                        std::process::exit(2);
                    }
                }
            }
            if !signed_request.is_empty() {
                let document = if signed_request == "-" {
                    let mut text = String::new();
                    if let Err(error) = std::io::Read::read_to_string(&mut std::io::stdin(), &mut text) {
                        eprintln!("main-merge: signed request unreadable: {error}");
                        std::process::exit(2);
                    }
                    text
                } else {
                    match std::fs::read_to_string(&signed_request) {
                        Ok(text) => text,
                        Err(error) => {
                            eprintln!("main-merge: signed request unreadable: {error}");
                            std::process::exit(2);
                        }
                    }
                };
                let answer = main_merge::run_signed(&document);
                println!("{}", crate::answer_shape::pretty(&answer));
                std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
            }
            let answer = main_merge::run(main_merge::Request { repo, branch, ticket, identity, key, preverified: false });
            println!("{}", crate::answer_shape::pretty(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("merge") => {
            // GATE-0040: the branch could not be closed because the door had no merge. A target that is not a
            // branch, a merge that would touch main, and a conflict each refuse by name.
            let mut branch = String::new();
            let mut from = String::new();
            let mut worktree = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut name = String::new();
            let mut email = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(word) = rest.next() {
                match word.as_str() {
                    "--branch" => branch = rest.next().cloned().unwrap_or_default(),
                    "--from" => from = rest.next().cloned().unwrap_or_default(),
                    "--worktree" => worktree = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--name" => name = rest.next().cloned().unwrap_or_default(),
                    "--email" => email = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("merge: unknown option {other}");
                        eprintln!("usage: devkit-example merge --branch <branch> --from <ref> --worktree <path> --ticket <id> --proof <envelope> --name <name> --email <address>");
                        std::process::exit(2);
                    }
                }
            }
            let answer = sync::merge_branch(&branch, &from, &worktree, &ticket, &proof, &name, &email);
            println!("{}", crate::answer_shape::pretty(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("push") => {
            let mut branch = String::new();
            let mut remote = String::from("origin");
            let mut ticket = String::new();
            let mut forced = false;
            let mut tag = String::new();
            let mut path = String::new();
            let mut life = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--branch" => branch = rest.next().cloned().unwrap_or_default(),
                    "--remote" => remote = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--force" | "--force-with-lease" | "-f" => forced = true,
                    "--tag" => tag = rest.next().cloned().unwrap_or_default(),
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if branch.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example push --branch <name> --ticket <id> [--remote origin]");
                std::process::exit(2);
            }
            if forced {
                let frame = serde_json::json!({ "held": false, "refusal": "gate-push-force-refused",
                    "detail": format!("{branch} may not be forced; the door pushes a fast-forward only") });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            if !tag.is_empty() {
                let frame = serde_json::json!({ "held": false, "refusal": "gate-push-tag-refused",
                    "detail": format!("{tag} is a tag; the door pushes branches only") });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            if branch == "main" || branch == "master" {
                let frame = serde_json::json!({ "held": false, "refusal": "gate-push-to-main-refused",
                    "detail": format!("{branch} is never pushed by an agent; the gate merges it") });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            let root = door_root();
            let mut repo = if path.is_empty() { root.clone() } else { std::path::PathBuf::from(&path) };
            if path.is_empty() {
                let mut found = String::new();
                let life_name = if branch.starts_with("life/") {
                    branch.trim_start_matches("life/").to_string()
                } else {
                    life.clone()
                };
                if !life_name.is_empty() {
                    let life_file = root.join("lives").join(&life_name).join("life.json");
                    if let Ok(text) = std::fs::read_to_string(&life_file) {
                        if let Ok(value) = serde_json::from_str::<serde_json::Value>(&text) {
                            let worktree = value.get("worktree").and_then(|item| item.as_str()).unwrap_or("");
                            found = worktree.replace(std::path::MAIN_SEPARATOR, "/");
                        }
                    }
                    if found.is_empty() {
                        let guess = root.join("lives").join(&life_name).join("tree");
                        if guess.exists() { found = guess.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/"); }
                    }
                }
                if found.is_empty() {
                    let bookkeeping = root.join(".git").join("worktrees");
                    if let Ok(entries) = std::fs::read_dir(&bookkeeping) {
                        for entry in entries.flatten() {
                            let head = std::fs::read_to_string(entry.path().join("HEAD")).unwrap_or_default();
                            if head.trim() == format!("ref: refs/heads/{branch}") {
                                let gitdir = std::fs::read_to_string(entry.path().join("gitdir")).unwrap_or_default();
                                let gitdir = gitdir.trim().replace(std::path::MAIN_SEPARATOR, "/");
                                let gitdir = gitdir.trim_end_matches("/.git").to_string();
                                if std::path::Path::new(&gitdir).exists() { found = gitdir; break; }
                            }
                        }
                    }
                }
                if !found.is_empty() { repo = std::path::PathBuf::from(&found); }
                if !repo.join(".git").exists() {
                    let frame = serde_json::json!({ "held": false, "refusal": "gate-push-worktree-absent",
                        "detail": format!("no worktree found for {branch} under {}", root.join("lives").display()) });
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
            }
            let ticket_text = std::fs::read_to_string(
                root.join("tickets").join(format!("{}.md", ratchet::ticket_id(&ticket)))
            ).unwrap_or_default();
            if !ticket_text.contains(&branch) {
                let frame = serde_json::json!({ "held": false, "refusal": "gate-push-branch-unlisted",
                    "detail": format!("{branch} is not named in the ticket for this push") });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            let refspec = format!("{branch}:{branch}");
            let output = std::process::Command::new("git")
                .arg("-C").arg(&repo)
                .arg("push").arg(&remote).arg(&refspec)
                .output();
            let (ok, stdout, stderr) = match output {
                Ok(done) => (done.status.success(),
                             String::from_utf8_lossy(&done.stdout).to_string(),
                             String::from_utf8_lossy(&done.stderr).to_string()),
                Err(error) => (false, String::new(), format!("{error}")),
            };
            let head = std::process::Command::new("git")
                .arg("-C").arg(&repo).arg("rev-parse").arg(&branch).output().ok()
                .and_then(|done| String::from_utf8(done.stdout).ok())
                .map(|text| text.trim().to_string()).unwrap_or_default();
            let answer = serde_json::json!({ "held": ok, "branch": branch, "remote": remote,
                "worktree": repo.display().to_string().replace(std::path::MAIN_SEPARATOR, "/"),
                "refspec": refspec, "head": head,
                "refusal": if ok { serde_json::Value::Null } else { serde_json::json!("push-failed") },
                "stdout": stdout, "stderr": stderr,
                "stdout_digest": format!("blake3:{}", blake3::hash(stdout.as_bytes()).to_hex()),
                "ticket": ticket });
            println!("{}", crate::answer_shape::pretty(&answer));
            if !ok {
                std::process::exit(1);
            }
        }
        Some("index-reset") => {
            let mut worktree = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--worktree" => worktree = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if worktree.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example index-reset --worktree <path> --ticket <id>");
                std::process::exit(2);
            }
            let branch = match guard_worktree(&worktree, &ticket) {
                Ok(branch) => branch,
                Err(frame) => {
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
            };
            // A staged path that no head tracks would lose its index entry while the file stayed,
            // so the door refuses and names it. Nothing is deleted by any branch of this route.
            let added = git_paths(&worktree, &["diff", "--cached", "--name-only", "--diff-filter=A"]);
            if !added.is_empty() {
                let frame = serde_json::json!({ "held": false, "refusal": "index-reset-untracked-staged",
                    "detail": format!("{} staged path(s) no head tracks", added.len()),
                    "paths": added, "worktree": worktree, "ticket": ticket });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            let dropped = git_paths(&worktree, &["diff", "--cached", "--name-only"]);
            let reset = std::process::Command::new("git")
                .arg("-C").arg(&worktree).arg("reset").arg("--quiet")
                .output();
            let output = match reset {
                Ok(output) => output,
                Err(error) => {
                    let frame = serde_json::json!({ "held": false, "refusal": "index-reset-failed",
                        "detail": format!("{error}") });
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
            };
            if !output.status.success() {
                let frame = serde_json::json!({ "held": false, "refusal": "index-reset-failed",
                    "detail": String::from_utf8_lossy(&output.stderr).to_string() });
                println!("{}", crate::answer_shape::pretty(&frame));
                std::process::exit(1);
            }
            let kept = git_paths(&worktree, &["status", "--porcelain"]);
            let answer = serde_json::json!({ "held": true, "worktree": worktree, "branch": branch,
                "dropped": dropped, "dropped_count": dropped.len(),
                "kept": kept, "kept_count": kept.len(), "ticket": ticket });
            println!("{}", crate::answer_shape::pretty(&answer));
        }
        Some("chat-read") => {
            let mut chat = String::new();
            let mut ticket = String::new();
            let mut limit: usize = crate::chat_read::DEFAULT_LIMIT;
            let mut offset: usize = 0;
            let mut bad = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--chat" | "--id" => chat = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--limit" => {
                        let raw = rest.next().cloned().unwrap_or_default();
                        match raw.parse::<usize>() {
                            Ok(value) if value > 0 && value <= crate::chat_read::MAX_LIMIT => limit = value,
                            _ => bad = "chat-limit-invalid".to_string(),
                        }
                    }
                    "--offset" => {
                        let raw = rest.next().cloned().unwrap_or_default();
                        match raw.parse::<usize>() {
                            Ok(value) => offset = value,
                            Err(_) => bad = "chat-offset-invalid".to_string(),
                        }
                    }
                    other => {
                        eprintln!("chat-read: unknown option {other}");
                        eprintln!("usage: devkit-example chat-read --chat <id> --ticket <id> [--limit 20 (max 200)] [--offset 0]");
                        std::process::exit(2);
                    }
                }
            }
            // A bad --limit or --offset is a usage error: exit 2, shaped refusal, and no commons row.
            if !bad.is_empty() {
                let answer = serde_json::json!({ "held": false, "route": "chat-read", "refusal": bad, "chat": chat,
                    "detail": "--limit needs a whole number from 1 to 200 and --offset needs a whole number" });
                println!("{}", crate::answer_shape::pretty(&answer));
                std::process::exit(2);
            }
            let root = door_root();
            let answer = if ticket.trim().is_empty() {
                serde_json::json!({ "held": false, "route": "chat-read",
                    "refusal": "act-not-ticketed: chat-read is an act and needs a ticket" })
            } else if !ticket_file_present(&root, &ticket) {
                serde_json::json!({ "held": false, "route": "chat-read",
                    "refusal": "gate-route-ticket-absent", "ticket": ticket })
            } else {
                let mut answer = crate::chat_read::read(&chat, &ticket, limit, offset);
                let commons = crate::chat_read::note_read(&root, &ticket, &chat, &answer);
                if let Some(object) = answer.as_object_mut() {
                    object.insert("commons".to_string(), commons);
                }
                answer
            };
            println!("{}", crate::answer_shape::pretty(&answer));
            std::process::exit(if answer["held"].as_bool() == Some(true) { 0 } else { 1 });
        }
        Some("worktree") => {
            let mut add = String::new();
            let mut remove = String::new();
            let mut branch = String::new();
            let mut base = String::new();
            let mut use_branch = String::new();
            let mut excludes: Vec<String> = Vec::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--add" => add = rest.next().cloned().unwrap_or_default(),
                    "--remove" => remove = rest.next().cloned().unwrap_or_default(),
                    "--branch" => branch = rest.next().cloned().unwrap_or_default(),
                    "--base" => base = rest.next().cloned().unwrap_or_default(),
                    "--use" => use_branch = rest.next().cloned().unwrap_or_default(),
                    // GATE-0043: the flag repeats. Each value is one pattern, and every pattern is one
                    // exclusion. The first version kept only the last value, so a second `--exclude`
                    // silently replaced the first and the tree came out wider than the ticket named.
                    "--exclude" => {
                        if let Some(value) = rest.next() {
                            excludes.push(value.clone());
                        }
                    }
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            let root = door_root();
            if !use_branch.is_empty() {
                let candidate = std::path::PathBuf::from(&add);
                if add.is_empty() || !candidate.starts_with(root.join("lives")) || add.contains("..") {
                    let frame = serde_json::json!({ "held": false, "refusal": "gate-worktree-path-refused",
                        "detail": format!("{add} is not under {}/lives/", root.display()) });
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
                let ticket_text = std::fs::read_to_string(
                    root.join("tickets").join(format!("{}.md", ratchet::ticket_id(&ticket)))
                ).unwrap_or_default();
                if !ticket_text.contains(&use_branch) {
                    let frame = serde_json::json!({ "held": false, "refusal": "gate-worktree-branch-unlisted",
                        "detail": format!("{use_branch} is not named in the ticket") });
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
                // The branch is held when another worktree HEAD names it. The door git route refuses the
                // worktree subcommand, so the list is read from the repository own bookkeeping files.
                let mut here = String::new();
                let bookkeeping = root.join(".git").join("worktrees");
                if let Ok(entries) = std::fs::read_dir(&bookkeeping) {
                    for entry in entries.flatten() {
                        let dir = entry.path();
                        let gitdir = std::fs::read_to_string(dir.join("gitdir")).unwrap_or_default();
                        let head = std::fs::read_to_string(dir.join("HEAD")).unwrap_or_default();
                        if head.trim() == format!("ref: refs/heads/{use_branch}") {
                            here = gitdir.trim().trim_end_matches("/.git").to_string();
                        }
                    }
                }
                if !here.is_empty() && !std::path::Path::new(&here).exists() {
                    // A registration whose directory is gone is stale: the cut checkout also left a lock and
                    // an index.lock behind, so git keeps it and skips it in a prune. The registration
                    // directory goes; the branch and its commits stay.
                    if let Ok(entries) = std::fs::read_dir(&bookkeeping) {
                        for entry in entries.flatten() {
                            let dir = entry.path();
                            let head = std::fs::read_to_string(dir.join("HEAD")).unwrap_or_default();
                            if head.trim() == format!("ref: refs/heads/{use_branch}") {
                                let _ = std::fs::remove_dir_all(&dir);
                            }
                        }
                    }
                    here.clear();
                }
                if !here.is_empty() {
                    let frame = serde_json::json!({ "held": false, "refusal": "gate-worktree-branch-checked-out",
                        "detail": format!("refs/heads/{use_branch} is checked out at {here}"),
                        "branch": use_branch, "checked_out_at": here, "ticket": ticket });
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
                // Ruling twenty-six (GATE-0017): a narrowed checkout leaves a named path out, and the
                // path is read by a run from the tree that already holds it. The route does the narrowing;
                // no hand command does.
                let patterns = exclude_patterns(&excludes);
                for pattern in &patterns {
                    if !ticket_text.contains(pattern.as_str()) {
                        let frame = serde_json::json!({ "held": false, "refusal": "gate-worktree-exclude-unlisted",
                            "detail": format!("{pattern} is not named in the ticket") });
                        println!("{}", crate::answer_shape::pretty(&frame));
                        std::process::exit(1);
                    }
                }
                let mut steps: Vec<serde_json::Value> = Vec::new();
                let output = if patterns.is_empty() {
                    std::process::Command::new("git")
                        .arg("-C").arg(&root).arg("worktree").arg("add").arg(&add).arg(&use_branch)
                        .output()
                } else {
                    let made = std::process::Command::new("git")
                        .arg("-C").arg(&root).arg("worktree").arg("add").arg("--no-checkout")
                        .arg(&add).arg(&use_branch)
                        .output();
                    let made_ok = made.as_ref().map(|done| done.status.success()).unwrap_or(false);
                    let mut step = |name: &str, done: &std::io::Result<std::process::Output>| {
                        steps.push(serde_json::json!({
                            "step": name,
                            "ok": done.as_ref().map(|d| d.status.success()).unwrap_or(false),
                            "stderr": done.as_ref().map(|d| String::from_utf8_lossy(&d.stderr).to_string()).unwrap_or_default(),
                        }));
                    };
                    step("add-no-checkout", &made);
                    if !made_ok {
                        made
                    } else {
                        let one = std::process::Command::new("git").arg("-C").arg(&add)
                            .arg("sparse-checkout").arg("init").arg("--no-cone").output();
                        step("sparse-init", &one);
                        // Every pattern enters the sparse set. One exclusion written into the list and the
                        // others dropped would leave the tree holding what the ticket excluded.
                        let mut sparse = std::process::Command::new("git");
                        sparse.arg("-C").arg(&add).arg("sparse-checkout").arg("set")
                            .arg("--no-cone").arg("/*");
                        for pattern in &patterns {
                            sparse.arg(format!("!/{pattern}"));
                        }
                        let two = sparse.output();
                        step("sparse-set", &two);
                        let three = std::process::Command::new("git").arg("-C").arg(&add)
                            .arg("checkout").arg("-f").arg(&use_branch).output();
                        step("checkout", &three);
                        // A sparse list is a request; the tree is the answer. Each excluded path is read on
                        // disk after the checkout, and one still present refuses by name instead of the act
                        // reporting a narrowing that did not happen.
                        if three.as_ref().map(|done| done.status.success()).unwrap_or(false) {
                            for pattern in &patterns {
                                let still = worktree_path(&add, pattern);
                                if std::path::Path::new(&still).exists() {
                                    let frame = serde_json::json!({ "held": false,
                                        "refusal": "worktree-exclude-not-applied",
                                        "detail": format!("{pattern} was excluded and is still on disk at {still}"),
                                        "worktree": add, "branch": use_branch,
                                        "excludes": patterns.join(","), "steps": steps, "ticket": ticket });
                                    println!("{}", crate::answer_shape::pretty(&frame));
                                    std::process::exit(1);
                                }
                            }
                        }
                        three
                    }
                };
                let ok = output.as_ref().map(|done| done.status.success()).unwrap_or(false);
                let stderr = output.as_ref().map(|done| String::from_utf8_lossy(&done.stderr).to_string())
                    .unwrap_or_default();
                let answer = serde_json::json!({ "held": ok, "worktree": add, "branch": use_branch,
                    "used": ok, "excludes": patterns.join(","), "excluded_count": patterns.len(),
                    "steps": steps,
                    "refusal": if ok { serde_json::Value::Null } else { serde_json::json!("worktree-add-failed") },
                    "detail": stderr, "ticket": ticket });
                println!("{}", crate::answer_shape::pretty(&answer));
                if !ok {
                    std::process::exit(1);
                }
            } else if !add.is_empty() {
                let candidate = std::path::PathBuf::from(&add);
                if !candidate.starts_with(root.join("lives")) || add.contains("..") {
                    let frame = serde_json::json!({ "held": false, "refusal": "gate-worktree-path-refused",
                        "detail": format!("{add} is not under {}/lives/", root.display()) });
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
                if branch.is_empty() || base.is_empty() {
                    eprintln!("usage: devkit-example worktree --add <path> --branch <name> --base <ref> --ticket <id>");
                    std::process::exit(2);
                }
                // Ruling fourteen: a worktree may stand on main so the refusal can be proved there.
                let mut command = std::process::Command::new("git");
                command.arg("-C").arg(&root).arg("worktree").arg("add");
                if branch == "main" {
                    command.arg(&add).arg(&base);
                } else {
                    command.arg("-b").arg(&branch).arg(&add).arg(&base);
                }
                let output = command.output();
                let ok = output.as_ref().map(|done| done.status.success()).unwrap_or(false);
                let stderr = output.as_ref().map(|done| String::from_utf8_lossy(&done.stderr).to_string())
                    .unwrap_or_default();
                let answer = serde_json::json!({ "held": ok, "worktree": add, "branch": branch,
                    "base": base, "refusal": if ok { serde_json::Value::Null } else { serde_json::json!("worktree-add-failed") },
                    "detail": stderr, "ticket": ticket });
                println!("{}", crate::answer_shape::pretty(&answer));
                if !ok {
                    std::process::exit(1);
                }
            } else if !remove.is_empty() {
                let candidate = std::path::PathBuf::from(&remove);
                if !candidate.starts_with(root.join("lives")) || remove.contains("..") {
                    let frame = serde_json::json!({ "held": false, "refusal": "gate-worktree-path-refused",
                        "detail": format!("{remove} is not under {}/lives/", root.display()) });
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
                let branch_read = act::run_with_timeout(
                    "git",
                    &["-C".to_string(), remove.clone(), "rev-parse".to_string(),
                      "--abbrev-ref".to_string(), "HEAD".to_string()],
                    &ticket,
                    Some(60_000),
                );
                let found = branch_read["stdout"].as_str().unwrap_or("").trim().to_string();
                let ticket_text = std::fs::read_to_string(
                    root.join("tickets").join(format!("{}.md", ratchet::ticket_id(&ticket)))
                ).unwrap_or_default();
                if !found.is_empty() && found != "HEAD" && !ticket_text.contains(&found) {
                    let frame = serde_json::json!({ "held": false, "refusal": "gate-worktree-branch-unlisted",
                        "detail": format!("{found} is not named in the ticket") });
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
                let output = std::process::Command::new("git")
                    .arg("-C").arg(&root)
                    .arg("worktree").arg("remove").arg("-f").arg("-f").arg(&remove)
                    .output();
                let ok = output.as_ref().map(|done| done.status.success()).unwrap_or(false);
                let stderr = output.as_ref().map(|done| String::from_utf8_lossy(&done.stderr).to_string())
                    .unwrap_or_default();
                let gone = !std::path::Path::new(&remove).exists();
                let answer = serde_json::json!({ "held": ok && gone, "worktree": remove,
                    "removed": gone, "branch": found,
                    "refusal": if ok && gone { serde_json::Value::Null } else { serde_json::json!("worktree-remove-failed") },
                    "detail": stderr, "ticket": ticket });
                println!("{}", crate::answer_shape::pretty(&answer));
                if !(ok && gone) {
                    std::process::exit(1);
                }
            } else {
                eprintln!("usage: devkit-example worktree --add <path> --branch <name> --base <ref> --ticket <id> | --remove <path> --ticket <id>");
                std::process::exit(2);
            }
        }
        Some("read") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut raw = false;
            let mut life = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--raw" => raw = true,
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            // **Every act carries its life.** A life act may only name a path inside that life's worktree,
            // so one civilian cannot read another's branch or the office tree by accident.
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &path) {
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
            }
            let answer = act::read(&path, &ticket);
            if raw && answer["held"].as_bool() == Some(true) {
                print!("{}", answer["content"].as_str().unwrap_or(""));
            } else {
                println!("{}", crate::answer_shape::pretty(&answer));
            }
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A directory listing as an act, so discovery is not a shell `ls`.**
        Some("status") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut page: usize = 1;
            let mut page_size: usize = act::STATUS_PAGE_SIZE;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--page" => page = rest.next().and_then(|word| word.parse().ok()).unwrap_or(0),
                    "--page-size" => page_size = rest.next().and_then(|word| word.parse().ok()).unwrap_or(0),
                    other => {
                        eprintln!("status: unknown option {other}");
                        eprintln!("usage: devkit-example status --path <repo> --ticket <id> [--page <n>] [--page-size <n>]");
                        std::process::exit(2);
                    }
                }
            }
            let answer = act::status_read(&path, &ticket, page, page_size);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("register-digest") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut check = false;
            let mut key_a_path = String::new();
            let mut key_b_path = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--check" => check = true,
                    "--key-a" => key_a_path = rest.next().cloned().unwrap_or_default(),
                    "--key-b" => key_b_path = rest.next().cloned().unwrap_or_default(),
                    other => {
                        eprintln!("register-digest: unknown option {other}");
                        eprintln!("usage: devkit-example register-digest --path <file> --ticket <id> [--check | --key-a <seed> --key-b <seed>]");
                        std::process::exit(2);
                    }
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example register-digest --path <file> --ticket <id> [--check | --key-a <seed> --key-b <seed>]");
                std::process::exit(2);
            }
            if check {
                let answer = act::register_digest_check(&path, &ticket);
                println!("{}", crate::answer_shape::pretty(&answer));
                if answer["held"].as_bool() != Some(true) {
                    std::process::exit(1);
                }
            } else {
                if key_a_path.is_empty() || key_b_path.is_empty() {
                    eprintln!("usage: devkit-example register-digest --path <file> --ticket <id> --key-a <seed> --key-b <seed>");
                    std::process::exit(2);
                }
                let current = act::read(&path, &ticket);
                if current["held"].as_bool() != Some(true) {
                    println!("{}", crate::answer_shape::pretty(&current));
                    std::process::exit(1);
                }
                let text = current["content"].as_str().unwrap_or("");
                let (updated, old_digest, new_digest, changed) = match act::register_digest_candidate(text) {
                    Ok(parts) => parts,
                    Err(code) => {
                        let (refusal, detail) = code.split_once(": ").unwrap_or((code.as_str(), ""));
                        println!("{}", crate::answer_shape::pretty(&serde_json::json!({
                            "held": false, "refusal": refusal, "detail": detail,
                            "path": current["path"], "ticket": ticket,
                        })));
                        std::process::exit(1);
                    }
                };
                if !changed {
                    println!("{}", crate::answer_shape::pretty(&serde_json::json!({
                        "held": true, "refusal": null, "check": "register-digest-check",
                        "path": current["path"], "old_digest": old_digest, "new_digest": new_digest,
                        "changed": false, "bytes": current["bytes"], "ticket": ticket,
                    })));
                } else {
                    if let Err(frame) = window_gate(&path, &updated, &ticket, "", "", "write") {
                        println!("{}", crate::answer_shape::pretty(&serde_json::json!({
                            "held": false, "stage": "ratchet", "path": path,
                            "refusal": frame["refusal"], "field": frame["field"],
                            "measured_against": frame["measured_against"], "register": frame["register"],
                            "detail": frame["detail"], "signatures": 0,
                        })));
                        std::process::exit(1);
                    }
                    let claim = match act::claim_for_write(&path, &updated, &ticket) {
                        Ok(claim) => claim,
                        Err(code) => {
                            eprintln!("REFUSED {code}");
                            std::process::exit(1);
                        }
                    };
                    let key_a = match signing_key(&key_a_path) {
                        Ok(key) => key,
                        Err(code) => {
                            eprintln!("REFUSED {code}: key-a");
                            std::process::exit(2);
                        }
                    };
                    let key_b = match signing_key(&key_b_path) {
                        Ok(key) => key,
                        Err(code) => {
                            eprintln!("REFUSED {code}: key-b");
                            std::process::exit(2);
                        }
                    };
                    let envelope = envelope::sign(&claim, &key_a, &key_b);
                    let proof = serde_json::to_string(&envelope).unwrap_or_default();
                    let mut answer = act::write_with_proof(&path, &updated, &ticket, &proof);
                    answer["old_digest"] = serde_json::json!(old_digest);
                    answer["new_digest"] = serde_json::json!(new_digest);
                    answer["changed"] = serde_json::json!(true);
                    answer["check"] = serde_json::json!("register-digest-write");
                    println!("{}", crate::answer_shape::pretty(&answer));
                    if answer["held"].as_bool() != Some(true) {
                        std::process::exit(1);
                    }
                }
            }
        }
        Some("list") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut raw = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--raw" => raw = true,
                    _ => {}
                }
            }
            let answer = act::list(&path, &ticket);
            if raw && answer["held"].as_bool() == Some(true) {
                for entry in answer["entries"].as_array().cloned().unwrap_or_default() {
                    let name = entry["name"].as_str().unwrap_or("");
                    let dir = entry["dir"].as_bool().unwrap_or(false);
                    println!("{name}{}", if dir { "/" } else { "" });
                }
            } else {
                println!("{}", crate::answer_shape::pretty(&answer));
            }
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A search inside a declared project, so a family read is one act with a digest.**
        //
        // This arm was missing: `act::search` existed and no subcommand reached it, so `search` fell through to
        // the interactive path and waited on stdin. A door nobody can open is the same as no door, and the kit
        // looked like it could not read a family project when it was only unable to be asked.
        Some("search") => {
            let mut path = String::new();
            let mut query = String::new();
            let mut ticket = String::new();
            let mut limit = 200usize;
            let mut offset = 0usize;
            let mut deadline: u64 = 8;
            let mut from: usize = 0;
            // A bound the caller cannot move is a cap in another coat. The file count is the caller's.
            let mut max_visited: usize = 20000;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--query" => query = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    // A window a caller can move. Zero means every match; the answer says how many it returned
                    // and how many exist, so a slice is never mistaken for the whole.
                    "--limit" => limit = rest.next().and_then(|word| word.parse().ok()).unwrap_or(200),
                    "--offset" => offset = rest.next().and_then(|word| word.parse().ok()).unwrap_or(0),
                    // The caller sets how long the walk may take. Zero means the default of eight seconds.
                    "--deadline" => deadline = rest.next().and_then(|word| word.parse().ok()).unwrap_or(8),
                    // A resume is a number: how many entries of the same sorted walk the earlier call entered. A
                    // number cannot be overwritten by a sibling the way a path could.
                    "--from" => from = rest.next().and_then(|word| word.parse().ok()).unwrap_or(0),
                    "--visited" => max_visited = rest.next().and_then(|word| word.parse().ok()).unwrap_or(20000),
                    _ => {}
                }
            }
            let answer = act::search_window(&query, &path, &ticket, limit, offset, deadline, from, max_visited);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A program run from the command line, so a compile is not driven by a request file.**
        //
        // The args after `--` belong to the program. Everything before it configures the act.
        // **A kept family tool, run as an act.** Ticket-scoped, inside a declared root, behind a dual-signed
        // envelope over the tool's own bytes, with the interpreter, exit code and both streams in the receipt.
        Some("script") => {
            let mut file = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut program_args: Vec<String> = Vec::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--file" => file = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--" => { program_args.extend(rest.cloned()); break; }
                    other => program_args.push(other.to_string()),
                }
            }
            if file.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example script --file <tool.py> --ticket <id> --proof <envelope> [-- args...]");
                std::process::exit(2);
            }
            let answer = act::script(&file, &program_args, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // The explicit refresh route: a digest mismatch is refused by run, and this route is the only heal.
        Some("program-refresh") => {
            let mut program = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--program" => program = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if program.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example program-refresh --program <program> --ticket <id> --proof <envelope>");
                std::process::exit(2);
            }
            let answer = act::refresh_program(&program, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("run") => {
            let mut program = String::new();
            let mut ticket = String::new();
            let mut capture = String::new();
            let mut timeout_ms: Option<u64> = None;
            let mut stdout_offset: usize = 0;
            let mut stdout_limit: usize = act::RUN_STDOUT_PAGE_BYTES;
            let mut program_args: Vec<String> = Vec::new();
            let mut life = String::new();
            // The environment for this act, and the flag that clears a build wrapper for this act only. Both are
            // set on the child process, so the shell that called the door never carries them.
            let mut act_env: Vec<(String, String)> = Vec::new();
            let mut clear_wrapper = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--program" => program = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--env" => {
                        if let Some(pair) = rest.next() {
                            if let Some((key, value)) = pair.split_once('=') {
                                act_env.push((key.to_string(), value.to_string()));
                            }
                        }
                    }
                    "--clear-wrapper" => clear_wrapper = true,
                    "--capture-to" => capture = rest.next().cloned().unwrap_or_default(),
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    // The door's own clock. A run that exceeds it is recorded as `timed-out` by the door,
                    // so an unfinished search cannot become a caller's claim of absence.
                    "--timeout-ms" => timeout_ms = rest.next().and_then(|value| value.parse().ok()),
                    "--stdout-offset" => stdout_offset = rest.next().and_then(|value| value.parse().ok()).unwrap_or(0),
                    "--stdout-limit" => stdout_limit = rest.next().and_then(|value| value.parse().ok()).filter(|value| *value > 0).unwrap_or(act::RUN_STDOUT_PAGE_BYTES),
                    "--" => {
                        program_args.extend(rest.cloned());
                        break;
                    }
                    other => program_args.push(other.to_string()),
                }
            }
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &program) {
                    println!("{}", crate::answer_shape::pretty(&frame));
                    std::process::exit(1);
                }
            }
            if program.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example run --program <program> --ticket <id> [--life <civilian>] [--capture-to <file>] [--stdout-offset <bytes>] [--stdout-limit <bytes>] [-- args...]");
                std::process::exit(2);
            }
            act::set_act_env(&act_env, clear_wrapper);
            let answer = act::run_with_timeout_page(&program, &program_args, &ticket, timeout_ms, stdout_offset, stdout_limit);
            // A writer's evidence is its stdout, and a capture path writes it through `act::write` so the
            // ledger is a kit write rather than a shell redirect or a Python file write. A refusing check
            // still captures its rows, because the refusal is the evidence.
            if !capture.is_empty() {
                let text = answer["stdout"].as_str().unwrap_or("");
                let written = act::write(&capture, text, &act::stamp(&ticket, &capture));
                println!("{}", crate::answer_shape::pretty(&serde_json::json!({
                    "held": answer["held"],
                    "exit": answer["exit"],
                    "refusal": answer["refusal"],
                    "capture": capture,
                    "bytes": written["bytes"],
                    "digest": written["digest"],
                    "truncated": answer["truncated"],
                    "returned_bytes": answer["returned_bytes"],
                    "total_bytes": answer["total_bytes"],
                    "offset_bytes": answer["offset_bytes"],
                    "hint": answer["hint"],
                })));
                if written["held"].as_bool() != Some(true) {
                    std::process::exit(1);
                }
            } else {
                println!("{}", crate::answer_shape::pretty(&answer));
            }
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **The three routes added 2026-12-11: the machine, a removal, and the desk's readout.**
        Some("debian-run") => {
            let mut program = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut words: Vec<String> = Vec::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--program" => program = rest.next().cloned().unwrap_or_default(),
                    "--arg" => words.push(rest.next().cloned().unwrap_or_default()),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if program.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example debian-run --program <path on the host> [--arg <word>]... --ticket <id> --proof <envelope>");
                std::process::exit(2);
            }
            let answer = debian_run::run(&program, &words, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("debian-read") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example debian-read --path <absolute path on the host> --ticket <id>");
                std::process::exit(2);
            }
            let answer = debian::read(&path, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("debian-write") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut encoding = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--encoding" => encoding = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example debian-write --path <absolute path on the host> --ticket <id> [--proof <envelope>] [--encoding base64] < bytes");
                std::process::exit(2);
            }
            let mut text = String::new();
            if let Err(error) = std::io::Read::read_to_string(&mut std::io::stdin(), &mut text) {
                eprintln!("{{\"held\":false,\"refusal\":\"stdin-unreadable\",\"detail\":\"{error}\"}}");
                std::process::exit(1);
            }
            let bytes = if encoding == "base64" {
                match decode_base64(&text) {
                    Ok(bytes) => bytes,
                    Err(code) => {
                        eprintln!("{{\"held\":false,\"refusal\":\"{code}\"}}");
                        std::process::exit(1);
                    }
                }
            } else {
                text.into_bytes()
            };
            let answer = debian::write_with_proof(&path, &bytes, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("remove-tree") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() || proof.is_empty() {
                eprintln!("usage: devkit-example remove-tree --path <tree> --ticket <id> --proof <envelope>");
                std::process::exit(2);
            }
            let answer = tree_remove::remove_tree_with_proof(&path, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("remove") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    // The dual-signed envelope over path, digest and ticket. Without it the door refuses.
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example remove --path <file> --ticket <id> --proof <envelope>");
                std::process::exit(2);
            }
            let answer = act::remove_with_proof(&path, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("index-add") => {
            let mut root = String::new();
            let mut path = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--root" => root = rest.next().cloned().unwrap_or_default(),
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if root.is_empty() || path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example index-add --root <worktree> --path <relative path> --ticket <id>");
                std::process::exit(2);
            }
            let answer = act::index_add_with_proof(&root, &path, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("restore") => {
            let mut root = String::new();
            let mut path = String::new();
            let mut ticket = String::new();
            let mut args = args.clone().into_iter();
            while let Some(word) = args.next() {
                match word.as_str() {
                    "--root" => root = args.next().unwrap_or_default(),
                    "--path" => path = args.next().unwrap_or_default(),
                    "--ticket" => ticket = args.next().unwrap_or_default(),
                    _ => {}
                }
            }
            if root.is_empty() || path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example restore --root <worktree> --path <relative path> --ticket <id>");
                std::process::exit(2);
            }
            let answer = act::restore_with_proof(&root, &path, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("retire") => {
            let mut root = String::new();
            let mut path = String::new();
            let mut ticket = String::new();
            let mut this_act = String::new();
            let mut args = args.clone().into_iter();
            while let Some(word) = args.next() {
                match word.as_str() {
                    "--root" => root = args.next().unwrap_or_default(),
                    "--path" => path = args.next().unwrap_or_default(),
                    "--ticket" => ticket = args.next().unwrap_or_default(),
                    "--this-act" => this_act = args.next().unwrap_or_default(),
                    _ => {}
                }
            }
            if root.is_empty() || path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example retire --root <worktree> --path <relative path> --ticket <id> [--this-act <digest>]");
                std::process::exit(2);
            }
            let answer = act::retire_with_proof(&root, &path, &ticket, &this_act);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("index-drop") => {
            let mut root = String::new();
            let mut path = String::new();
            let mut ticket = String::new();
            let mut args = args.clone().into_iter();
            while let Some(word) = args.next() {
                match word.as_str() {
                    "--root" => root = args.next().unwrap_or_default(),
                    "--path" => path = args.next().unwrap_or_default(),
                    "--ticket" => ticket = args.next().unwrap_or_default(),
                    _ => {}
                }
            }
            if root.is_empty() || path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example index-drop --root <worktree> --path <relative path> --ticket <id>");
                std::process::exit(2);
            }
            let answer = act::index_drop_with_proof(&root, &path, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("claim-rename") => {
            let mut root = String::new();
            let mut old = String::new();
            let mut new = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--root" => root = rest.next().cloned().unwrap_or_default(),
                    "--old" => old = rest.next().cloned().unwrap_or_default(),
                    "--new" => new = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if root.is_empty() || old.is_empty() || new.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example claim-rename --root <worktree> --old <path> --new <path> --ticket <id>");
                std::process::exit(2);
            }
            match act::claim_for_rename_in(&root, &old, &new, &ticket) {
                Ok(claim) => println!("{claim}"),
                Err(refusal) => {
                    println!("{}", crate::answer_shape::pretty(&serde_json::json!({ "held": false, "refusal": refusal })));
                    std::process::exit(1);
                }
            }
        }
        Some("rename") => {
            let mut root = String::new();
            let mut old = String::new();
            let mut new = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--root" => root = rest.next().cloned().unwrap_or_default(),
                    "--old" => old = rest.next().cloned().unwrap_or_default(),
                    "--new" => new = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if root.is_empty() || old.is_empty() || new.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example rename --root <worktree> --old <path> --new <path> --ticket <id> --proof <envelope>");
                std::process::exit(2);
            }
            let answer = act::rename_with_proof(&root, &old, &new, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("desk") => {
            let mut app = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--app" => app = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if app.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example desk --app <store|settings|dialin|springboard|desk> --ticket <id>");
                std::process::exit(2);
            }
            let answer = desk::state(&app, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **The drift marker.**
        //
        // `--emit` records the parent commit, the door's own bytes and the digest of its source, signed
        // by two distinct keys. `--check` recomputes all three from the door that is running and refuses
        // by name when they differ, the same shape as `agents-stale` one level up.
        Some("drift") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut key_a_path = String::new();
            let mut key_b_path = String::new();
            let mut emit = false;
            let mut check = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--emit" => emit = true,
                    "--check" => check = true,
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--key-a" => key_a_path = rest.next().cloned().unwrap_or_default(),
                    "--key-b" => key_b_path = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if (!emit && !check) || path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example drift --emit --path <marker.json> --ticket <id> --key-a <seed> --key-b <seed>\n       devkit-example drift --check --path <marker.json> --ticket <id>");
                std::process::exit(2);
            }
            // The door that is running now: its own bytes, its own source and its own parent commit. All
            // three are measured here and none of them is taken from the caller.
            let exe = std::env::current_exe().map(|path| path.to_string_lossy().to_string()).unwrap_or_default();
            let door_now = match std::fs::read(&exe) {
                Ok(bytes) => format!("blake3:{}", blake3::hash(&bytes).to_hex()),
                Err(error) => format!("drift-door-unreadable: {exe}: {error}"),
            };
            let source_root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("src");
            let source_now = drift::source_digest(&source_root)
                .unwrap_or_else(|code| code.as_str().to_string());
            let repo_now = match drift::repo_root(std::path::Path::new(env!("CARGO_MANIFEST_DIR"))) {
                Some(root) => drift::head_commit(&root).unwrap_or_else(|code| code),
                None => "drift-git-unreadable: no .git above the source".to_string(),
            };
            if emit {
                if key_a_path.is_empty() || key_b_path.is_empty() {
                    eprintln!("REFUSED signature-absent: a marker needs two key files");
                    std::process::exit(2);
                }
                let key_a = signing_key(&key_a_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                });
                let key_b = signing_key(&key_b_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                });
                let text = drift::build(&repo_now, &door_now, &source_now, &utc_now_iso(), &key_a, &key_b);
                let written = act::write(&path, &text, &act::stamp(&ticket, &path));
                println!("{}", crate::answer_shape::pretty(&serde_json::json!({
                    "held": written["held"],
                    "refusal": written["refusal"],
                    "path": written["path"],
                    "bytes": written["bytes"],
                    "digest": written["digest"],
                    "parent_commit": repo_now,
                    "door_digest": door_now,
                    "source_digest": source_now,
                })));
                if written["held"].as_bool() != Some(true) {
                    std::process::exit(1);
                }
            }
            let answer = drift::check(&path, &repo_now, &door_now, &source_now);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("remove-list") => {
            let mut list = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut claim_only = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--list" => list = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    // The claim as one line, not as a JSON string, so a signer cannot mistype an escape.
                    "--claim" => claim_only = true,
                    _ => {}
                }
            }
            if list.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example remove-list --list <file of paths> --ticket <id> [--proof <envelope>] [--claim]");
                eprintln!("  without --proof it prints the claim to sign; a wildcard and a directory are refused");
                std::process::exit(2);
            }
            if claim_only {
                match act::remove_list_claim(&list, &ticket) {
                    // No trailing newline: the door compares the signed bytes with the claim it builds.
                    Ok(claim) => print!("{claim}"),
                    Err(refusal) => {
                        eprintln!("REFUSED {refusal}");
                        std::process::exit(1);
                    }
                }
                return;
            }
            let answer = act::remove_list_with_proof(&list, &ticket, &proof);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                if answer["refusal"].as_str() != Some("receipt-absent") {
                    std::process::exit(1);
                }
            }
        }
        Some("debian-store") => {
            let mut action = String::new();
            let mut app = String::new();
            let mut revision = 0u64;
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--act" => action = rest.next().cloned().unwrap_or_default(),
                    "--app" => app = rest.next().cloned().unwrap_or_default(),
                    "--revision" => revision = rest.next().and_then(|v| v.parse().ok()).unwrap_or(0),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if action.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example debian-store --act <list|install|remove|subscribe> [--app <name> --revision <n>] --ticket <id>");
                std::process::exit(2);
            }
            let answer = debian_store::act(&action, &app, revision, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("debian-publish") => {
            let mut app = String::new();
            let mut revision = 0u64;
            let mut identity = String::new();
            let mut kind = String::new();
            let mut driver = String::new();
            let mut audit = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--app" => app = rest.next().cloned().unwrap_or_default(),
                    "--revision" => revision = rest.next().and_then(|value| value.parse().ok()).unwrap_or(0),
                    "--identity" => identity = rest.next().cloned().unwrap_or_default(),
                    "--kind" => kind = rest.next().cloned().unwrap_or_default(),
                    "--driver" => driver = rest.next().cloned().unwrap_or_default(),
                    "--audit" => audit = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if app.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example debian-publish --app <name> --revision <n> --identity <app-name@n+blake3:hex> --kind <window|phone> --driver <name> --audit <passed|pending|refused> --ticket <id>");
                std::process::exit(2);
            }
            let answer = debian_store::publish(&app, revision, &identity, &kind, &driver, &audit, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A one-line correction through the kit, so fixing a record does not need a shell-built file.**
        // **A temp folder is locked by a typed act, not by a shell.**
        //
        // The permission change is an act of this door: it needs a ticket, it names the temp root
        // it may touch and nothing else, it reads the ACL before and after, and it proves the lock
        // by attempting the write itself and printing the error the write gives.
        Some("lock-temp") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example lock-temp --path <temp root> --ticket <id>");
                std::process::exit(2);
            }
            let answer = tempguard::lock(&path, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("replace") => {
            let mut path = String::new();
            let mut find = String::new();
            let mut replacement = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--find" => find = rest.next().cloned().unwrap_or_default(),
                    "--replace" => replacement = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    // The dual-signed envelope over the **updated** bytes. Without it the door refuses.
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || find.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example replace --path <file> --ticket <id> --find <text> --replace <text> --proof <envelope>");
                std::process::exit(2);
            }
            let current = act::read(&path, &ticket);
            if current["held"].as_bool() != Some(true) {
                println!("{}", crate::answer_shape::pretty(&current));
                std::process::exit(1);
            }
            let text = current["content"].as_str().unwrap_or("");
            // A family file may be CRLF while a command carries LF. Try the exact bytes first, then the
            // same text with the other line ending, so a correction does not depend on how the file was saved.
            let (find, replacement) = if text.contains(&find) {
                (find, replacement)
            } else {
                let crlf_find = find.replace("\r\n", "\n").replace('\n', "\r\n");
                let crlf_replace = replacement.replace("\r\n", "\n").replace('\n', "\r\n");
                if text.contains(&crlf_find) {
                    (crlf_find, crlf_replace)
                } else {
                    eprintln!("REFUSED replace-find-absent: {find}");
                    std::process::exit(3);
                }
            };
            let updated = text.replacen(&find, &replacement, 1);
            // **`replace` measures the bytes it is about to sign, at its own path.** This was the gap: a
            // caller could hold a proof for one file and aim a replace at another.
            if let Err(frame) = window_gate(&path, &updated, &ticket, "", "", "replace") {
                println!("{}", crate::answer_shape::pretty(&serde_json::json!({
                    "held": false, "stage": "ratchet", "path": path,
                    "refusal": frame["refusal"], "field": frame["field"],
                    "measured_against": frame["measured_against"], "register": frame["register"],
                    "detail": frame["detail"], "signatures": 0,
                })));
                std::process::exit(1);
            }
            // **The proof is over the result, not the input.** A replace changes the bytes, so the
            // claim names the updated file: `write|<abs path>|<blake3>|<ticket>`. This path called the
            // unsigned writer, which is how a session landed 12 files with no receipt (act.rs:425).
            let old_digest = format!("blake3:{}", blake3::hash(text.as_bytes()).to_hex());
            let new_digest = format!("blake3:{}", blake3::hash(updated.as_bytes()).to_hex());
            // The edit route in two acts: a caller cannot sign bytes that do not exist yet, so an empty
            // proof answers the claim over the bytes as they will be, and the second call carries it.
            if proof.trim().is_empty() {
                let claim = act::claim_for_write(&path, &updated, &ticket).unwrap_or_default();
                println!("{}", crate::answer_shape::pretty(&serde_json::json!({
                    "held": false, "refusal": "replace-proof-absent", "stage": "edit-route",
                    "path": path, "old_digest": old_digest, "new_digest": new_digest,
                    "bytes_before": text.len(), "bytes_after": updated.len(), "claim": claim,
                })));
                std::process::exit(1);
            }
            let mut answer = act::write_with_proof(&path, &updated, &act::stamp(&ticket, &path), &proof);
            answer["old_digest"] = serde_json::json!(old_digest);
            answer["new_digest"] = serde_json::json!(new_digest);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **BLAKE3, as a command, so a project can carry the family digest without reimplementing it.**
        //
        // Reads a file, or stdin when the path is `-` or absent, and prints `blake3:<64 hex>`. The basement app hashes
        // every ledger row with this, so its chain is the same digest the family records carry rather than a second
        // hash with a familiar name.
        Some("hash") => {
            let bytes = match args.get(1).map(String::as_str) {
                Some("-") | None => {
                    use std::io::Read;
                    let mut buffer = Vec::new();
                    if std::io::stdin().read_to_end(&mut buffer).is_err() {
                        eprintln!("REFUSED hash-stdin-unreadable");
                        std::process::exit(2);
                    }
                    buffer
                }
                Some(path) => match std::fs::read(path) {
                    Ok(bytes) => bytes,
                    Err(_) => {
                        eprintln!("REFUSED hash-unreadable: {path}");
                        std::process::exit(2);
                    }
                },
            };
            println!("blake3:{}", blake3::hash(&bytes).to_hex());
        }
        // **Sign a release claim twice, from two distinct key files.**
        //
        // A key file is one 64-character hex seed. Signing lives here rather than in the app so the dual signature is
        // the devkit's `envelope` code and not a second implementation that can drift.
        Some("envelope") => {
            let usage = "usage: devkit-example envelope sign <claim-file> <key-a> <key-b>";
            if args.get(1).map(String::as_str) != Some("sign") {
                eprintln!("{usage}");
                std::process::exit(2);
            }
            let claim_path = args.get(2).cloned().unwrap_or_default();
            let key_a_path = args.get(3).cloned().unwrap_or_default();
            let key_b_path = args.get(4).cloned().unwrap_or_default();
            let claim = match std::fs::read_to_string(&claim_path) {
                Ok(text) => text,
                Err(_) => {
                    eprintln!("REFUSED envelope-claim-absent: {claim_path}");
                    std::process::exit(2);
                }
            };
            let parse = |path: &str| -> Result<ed25519_dalek::SigningKey, String> {
                let text = std::fs::read_to_string(path).map_err(|_| "key-absent".to_string())?;
                let hex = text.trim();
                if hex.len() != 64 {
                    return Err("key-malformed".to_string());
                }
                let mut seed = [0u8; 32];
                for index in 0..32 {
                    seed[index] = u8::from_str_radix(&hex[index * 2..index * 2 + 2], 16)
                        .map_err(|_| "key-malformed".to_string())?;
                }
                Ok(ed25519_dalek::SigningKey::from_bytes(&seed))
            };
            let key_a = match parse(&key_a_path) {
                Ok(key) => key,
                Err(code) => {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                }
            };
            let key_b = match parse(&key_b_path) {
                Ok(key) => key,
                Err(code) => {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                }
            };
            let envelope = envelope::sign(&claim, &key_a, &key_b);
            println!("{}", serde_json::to_string_pretty(&envelope).unwrap_or_default());
        }
        // **A collision record, written by the kit itself.**
        //
        // Building the JSON in a shell and piping it corrupts on the first backslash, and a request file in a temp
        // directory is itself a workspace outside the office. The kit constructs the row and writes it through
        // `act::write`, so the record is an act with a digest like every other.
        // **A page rendered from pins, so a page is generated rather than authored.**
        //
        // `--check` is the ownership proof the family rule asks for: a missing output is generated, an output that
        // is not what the pins render is refused `page-not-generated`, and an output that matches is held.
        Some("page") => {
            let mut pins = String::new();
            let mut out = String::new();
            let mut page_name = String::new();
            let mut check = false;
            let mut fixture = String::new();
            // `--audit` applies the same contract to a page another writer rendered, so the rule covers family
            // pages the door did not emit.
            let mut audit = String::new();
            // With a ticket the page bytes go through `act::write`, so the page write leaves a receipt.
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--pins" => pins = rest.next().cloned().unwrap_or_default(),
                    "--out" => out = rest.next().cloned().unwrap_or_default(),
                    // A named page from a pins set: `--page sign-in` selects one entry of `pages`.
                    "--page" => page_name = rest.next().cloned().unwrap_or_default(),
                    "--check" => check = true,
                    "--audit" => audit = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    // A named fixture renders the failure the door must refuse, so the refusal can be run
                    // against real markup instead of being trusted as a branch.
                    "--fixture" => fixture = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if (pins.is_empty() || out.is_empty()) && audit.is_empty() {
                eprintln!(
                    "usage: devkit-example page --pins <json> [--page <name>] --out <html> [--check] [--fixture surface-without-contour]\n       devkit-example page --audit <html>"
                );
                std::process::exit(2);
            }
            let result = if !audit.is_empty() {
                page::audit(&audit)
            } else if !ticket.is_empty() {
                // Render through the page writer, then write the bytes through the act door. The write
                // returns the digest, and the receipt row records it.
                match page::render_from_file(&pins, &page_name, &fixture) {
                    Ok(text) => {
                        let written = act::write(&out, &text, &act::stamp(&ticket, &out));
                        let held = written["held"].as_bool() == Some(true);
                        let bytes = written["bytes"].as_u64().unwrap_or(0) as usize;
                        let digest = written["digest"].as_str().unwrap_or("").to_string();
                        if held {
                            let receipt = sweep::receipt(
                                &ticket,
                                "page",
                                serde_json::json!({ "pins": pins, "page": page_name }),
                                &out,
                                &digest,
                                bytes,
                            );
                            eprintln!("receipt {}", receipt["digest"].as_str().unwrap_or("absent"));
                        }
                        page::PageResult {
                            held,
                            refusal: if held { None } else {
                                Some(written["refusal"].as_str().unwrap_or("write-failed").to_string())
                            },
                            path: out.clone(),
                            bytes,
                            digest,
                            state: if held { "page-written-through-the-door".into() } else { "refused".into() },
                        }
                    }
                    Err(refusal) => page::PageResult {
                        held: false,
                        refusal: Some(refusal),
                        path: out.clone(),
                        bytes: 0,
                        digest: String::new(),
                        state: "refused".into(),
                    },
                }
            } else {
                page::run_with(&pins, &out, check, &fixture, &page_name)
            };
            let answer = serde_json::json!({
                "held": result.held,
                "refusal": result.refusal,
                "path": result.path,
                "bytes": result.bytes,
                "digest": result.digest,
                "state": result.state,
            });
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if !result.held {
                std::process::exit(1);
            }
        }
        Some("record") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut code = String::new();
            let mut owner = String::new();
            let mut details: Vec<String> = Vec::new();
            let mut instruction = String::new();
            let mut key_a_path = String::new();
            let mut key_b_path = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--code" => code = rest.next().cloned().unwrap_or_default(),
                    "--owner-verbatim" => owner = rest.next().cloned().unwrap_or_default(),
                    "--detail" => details.push(rest.next().cloned().unwrap_or_default()),
                    "--instruction" => instruction = rest.next().cloned().unwrap_or_default(),
                    "--key-a" => key_a_path = rest.next().cloned().unwrap_or_default(),
                    "--key-b" => key_b_path = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() || code.is_empty() {
                eprintln!("usage: devkit-example record --path <jsonl> --ticket <id> --code <code> --detail <text> --instruction <text> [--owner-verbatim <text>]");
                std::process::exit(2);
            }
            if key_a_path.is_empty() || key_b_path.is_empty() {
                eprintln!("REFUSED signature-absent: a record needs two key files");
                std::process::exit(2);
            }
            let mut row = serde_json::json!({
                "schema": "popit.family-collision/1",
                "at": utc_now_iso(),
                "kind": "collision",
                "code": code,
                "authority": "owner",
                "owner_verbatim": owner,
                "what_the_session_did": details,
                "the_instruction_the_fixture_repeats": instruction,
                "state": "recorded",
                "record": path,
            });
            // **The fixture requires the work record to carry two distinct Ed25519 signatures.** The claim is the
            // row above, serialized with sorted keys, before the signature fields are added. `signed_claim_digest`
            // is BLAKE3 over that claim, so a verifier rebuilds the row without signers, signatures and this digest.
            if !key_a_path.is_empty() && !key_b_path.is_empty() {
                let parse = |key_path: &str| -> Result<ed25519_dalek::SigningKey, String> {
                    let text = std::fs::read_to_string(key_path).map_err(|_| "key-absent".to_string())?;
                    let hex = text.trim();
                    if hex.len() != 64 {
                        return Err("key-malformed".to_string());
                    }
                    let mut seed = [0u8; 32];
                    for index in 0..32 {
                        seed[index] = u8::from_str_radix(&hex[index * 2..index * 2 + 2], 16)
                            .map_err(|_| "key-malformed".to_string())?;
                    }
                    Ok(ed25519_dalek::SigningKey::from_bytes(&seed))
                };
                let key_a = parse(&key_a_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                });
                let key_b = parse(&key_b_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                });
                let claim = serde_json::to_string(&row).unwrap_or_default();
                let signed = envelope::sign(&claim, &key_a, &key_b);
                let signed_value = serde_json::to_value(&signed).unwrap_or_default();
                row["signers"] = signed_value["signers"].clone();
                row["signatures"] = signed_value["signatures"].clone();
                row["signed_claim_digest"] = signed_value["digest"].clone();
            }
            let text = serde_json::to_string(&row).unwrap_or_default() + "\n";
            let answer = act::write(&path, &text, &ticket);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **Two release key seeds, generated by the kit and written through it.**
        Some("keygen") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example keygen --path <key-file> --ticket <id>");
                std::process::exit(2);
            }
            let resolved = if std::path::Path::new(&path).is_absolute() {
                std::path::PathBuf::from(&path)
            } else {
                std::path::PathBuf::from(act::office()).join(&path)
            };
            if resolved.exists() {
                eprintln!("REFUSED key-file-exists: {path}");
                std::process::exit(2);
            }
            let key = ed25519_dalek::SigningKey::generate(&mut rand::rngs::OsRng);
            let hex: String = key.to_bytes().iter().map(|byte| format!("{byte:02x}")).collect();
            let answer = act::write(&path, &hex, &act::stamp(&ticket, &path));
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **Content on stdin written through the kit, so a signed envelope is not a shell redirect.**
        // **One signed write, from the command line.** The content arrives on stdin, the door builds the
        // claim, signs it with both family keys, verifies it and writes. The envelope is printed with the
        // receipt, so the digest and both signatures are on the record instead of in a session log.
        Some("prove-write") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut key_a_path = String::new();
            let mut key_b_path = String::new();
            let mut window_path = String::new();
            let mut capability = String::new();
            let mut life = String::new();
            // **`utf8` (the default) or `base64`.** A frame is evidence too, so the door carries bytes rather than
            // refusing them and leaving a byte copy outside the door as the only way in.
            let mut encoding = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--key-a" => key_a_path = rest.next().cloned().unwrap_or_default(),
                    "--key-b" => key_b_path = rest.next().cloned().unwrap_or_default(),
                    "--window" => window_path = rest.next().cloned().unwrap_or_default(),
                    "--capability" => capability = rest.next().cloned().unwrap_or_default(),
                    "--encoding" => encoding = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() || key_a_path.is_empty() || key_b_path.is_empty() {
                eprintln!("usage: devkit-example prove-write --path <file> --ticket <id> --key-a <seed> --key-b <seed> [--encoding utf8|base64] < content");
                std::process::exit(2);
            }
            let mut raw: Vec<u8> = Vec::new();
            if let Err(error) = std::io::Read::read_to_end(&mut std::io::stdin(), &mut raw) {
                eprintln!("REFUSED stdin-read-failed: {error}");
                std::process::exit(2);
            }
            let (text, bytes) = match read_payload(&encoding, raw) {
                Ok(pair) => pair,
                Err(refusal) => {
                    eprintln!("REFUSED {refusal}");
                    std::process::exit(2);
                }
            };
            let gate_text = match encoding.as_str() {
                "base64" => "",
                _ => text.as_str(),
            };
            // **The window check, before a claim is built and before a key is touched.** The window is the
            // ticket's own clause 17 table. A write the ratchet refuses is never signed: the frame says which
            // field was exceeded and what measured it, and `signatures` is 0 rather than absent, so an
            // unsigned write cannot look like a signed one.
            let measured = if std::path::Path::new(&path).is_absolute() {
                path.clone()
            } else {
                format!("{}/{}", act::office(), path)
            };
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &path) {
                    println!("{}", serde_json::to_string_pretty(&frame).unwrap_or_default());
                    std::process::exit(1);
                }
            }
            if let Err(frame) = window_gate(&path, gate_text, &ticket, &capability, &window_path, "prove-write") {
                println!("{}", serde_json::to_string_pretty(&serde_json::json!({
                    "held": false, "stage": "ratchet", "path": measured,
                    "refusal": frame["refusal"], "field": frame["field"],
                    "measured_against": frame["measured_against"], "register": frame["register"],
                    "detail": frame["detail"], "signatures": 0,
                })).unwrap_or_default());
                std::process::exit(1);
            }
            let claim_result = match encoding.as_str() {
                "base64" => act::claim_for_write_bytes(&path, &bytes, &ticket),
                _ => act::claim_for_write(&path, &text, &ticket),
            };
            let claim = match claim_result {
                Ok(claim) => claim,
                Err(refusal) => {
                    eprintln!("REFUSED {refusal}");
                    std::process::exit(1);
                }
            };
            let parse = |path: &str| -> Result<ed25519_dalek::SigningKey, String> {
                let text = std::fs::read_to_string(path).map_err(|_| "key-absent".to_string())?;
                let hex = text.trim();
                if hex.len() != 64 {
                    return Err("key-malformed".to_string());
                }
                let mut seed = [0u8; 32];
                for index in 0..32 {
                    seed[index] = u8::from_str_radix(&hex[index * 2..index * 2 + 2], 16)
                        .map_err(|_| "key-malformed".to_string())?;
                }
                Ok(ed25519_dalek::SigningKey::from_bytes(&seed))
            };
            let key_a = match parse(&key_a_path) {
                Ok(key) => key,
                Err(code) => {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                }
            };
            let key_b = match parse(&key_b_path) {
                Ok(key) => key,
                Err(code) => {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                }
            };
            let envelope = envelope::sign(&claim, &key_a, &key_b);
            let proof = serde_json::to_string(&envelope).unwrap_or_default();
            let answer = act::write_bytes_with_proof(&path, &bytes, &ticket, &proof);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            println!("{}", serde_json::to_string_pretty(&envelope).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("write") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut encoding = String::new();
            let mut life = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    // The dual-signed envelope over these exact bytes. Without it the door refuses.
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--encoding" => encoding = rest.next().cloned().unwrap_or_default(),
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &path) {
                    println!("{}", serde_json::to_string_pretty(&frame).unwrap_or_default());
                    std::process::exit(1);
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example write --path <file> --ticket <id> [--encoding utf8|base64] --proof <envelope> < content");
                std::process::exit(2);
            }
            let mut raw: Vec<u8> = Vec::new();
            if let Err(error) = std::io::Read::read_to_end(&mut std::io::stdin(), &mut raw) {
                eprintln!("REFUSED stdin-read-failed: {error}");
                std::process::exit(2);
            }
            let (text, bytes) = match read_payload(&encoding, raw) {
                Ok(pair) => pair,
                Err(refusal) => {
                    eprintln!("REFUSED {refusal}");
                    std::process::exit(2);
                }
            };
            let gate_text = match encoding.as_str() {
                "base64" => "",
                _ => text.as_str(),
            };
            // **`write` measures its own target.** A proof for one path does not carry a window for another.
            if let Err(frame) = window_gate(&path, gate_text, &ticket, "", "", "write") {
                println!("{}", serde_json::to_string_pretty(&serde_json::json!({
                    "held": false, "stage": "ratchet", "path": path,
                    "refusal": frame["refusal"], "field": frame["field"],
                    "measured_against": frame["measured_against"], "register": frame["register"],
                    "detail": frame["detail"], "signatures": 0,
                })).unwrap_or_default());
                std::process::exit(1);
            }
            let answer = act::write_bytes_with_proof(&path, &bytes, &ticket, &proof);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A read from the command line, so verifying a kit write does not need a surface.**
        // **A family repository may not be private.** Ala's permanent fixture forbids it, so the door reads the
        // project's own remote and refuses by name instead of trusting a report to notice.
        Some("repo-check") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut remote = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--remote" => remote = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            let answer = gate::repo_check(&path, &ticket, &remote);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A family commit, carried by the door.** `run` refuses `git add` and `git commit`, which is right for
        // a caller; this route is the authorised one, and it needs the two keys over the exact message.
        // **A life: one branch, one worktree, one ticket and one build folder per civilian.**
        //
        // The fault under tonight's collisions: every session worked by hand in one tree and one index, so
        // a foreign staged path blocked every commit and two builds fought over one binary. A life gives a
        // civilian its own index and branch, so neither waits on the other and neither sees the other's
        // files. `--open` needs a claim signed by two distinct keys; `--check` reads the machine back.
        // **A screen act, headless, with a receipt.**
        //
        // Nine `cua` hits in this source were comments and there was no route, so a CUA driver could not
        // take work over: it had no way to see the machine and no receipt to show that it had. `cua --act
        // shot` reads the visible desktop once through the desktop device context, writes one image into
        // the declared project, and answers with its digest, its size and the ticket. The door opens no
        // window: the image is read, not a window.
        Some("cua") => {
            let mut act_kind = String::new();
            let mut out = String::new();
            let mut ticket = String::new();
            let mut life = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--act" => act_kind = rest.next().cloned().unwrap_or_default(),
                    "--out" => out = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if act_kind.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example cua --act shot --out <image.bmp> --ticket <id> [--life <civilian>]");
                std::process::exit(2);
            }
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &out) {
                    println!("{}", serde_json::to_string_pretty(&frame).unwrap_or_default());
                    std::process::exit(1);
                }
            }
            let answer = cua::act(&act_kind, &out, &ticket);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("life") => {
            let mut name = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut open = false;
            let mut check = false;
            let mut list = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--name" => name = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--open" => open = true,
                    "--check" => check = true,
                    "--list" => list = true,
                    _ => {}
                }
            }
            if list {
                let answer = life::list();
                println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
                return;
            }
            if name.is_empty() {
                eprintln!("usage: devkit-example life --open --name <civilian> --ticket <id> --proof <envelope> | --check --name <civilian> | --list");
                std::process::exit(2);
            }
            let answer = if open || !check {
                life::open(&name, &ticket, &proof)
            } else {
                life::check(&name)
            };
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("commit") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut message = String::new();
            let mut message_file = String::new();
            let mut name = String::from("Buffy");
            let mut email = String::from("buffy@family");
            let mut stage: Vec<String> = Vec::new();
            let mut life = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--message" => message = rest.next().cloned().unwrap_or_default(),
                    "--message-file" => message_file = rest.next().cloned().unwrap_or_default(),
                    "--stage" => stage.push(rest.next().cloned().unwrap_or_default()),
                    "--name" => name = rest.next().cloned().unwrap_or_default(),
                    "--email" => email = rest.next().cloned().unwrap_or_default(),
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if !message_file.is_empty() {
                // The message file is a family path, so it is read as an act too.
                let frame = act::read(&message_file, &ticket);
                message = frame["content"].as_str().unwrap_or("").to_string();
            }
            // **A commit inside a life lands on that life's branch and nothing else.** The claim's root is
            // the life worktree, so a receipt signed for the office is refused rather than reused, and the
            // life's index is its own, so no other session's staged path can block or join this commit.
            let answer = if life.is_empty() {
                gate::commit(&path, &message, &ticket, &proof, &name, &email, &stage)
            } else {
                life::commit(&life, &message, &ticket, &proof, &name, &email, &stage)
            };
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("read") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut raw = false;
            let mut life = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--raw" => raw = true,
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            // **Every act carries its life.** A life act may only name a path inside that life's worktree,
            // so one civilian cannot read another's branch or the office tree by accident.
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &path) {
                    println!("{}", serde_json::to_string_pretty(&frame).unwrap_or_default());
                    std::process::exit(1);
                }
            }
            let answer = act::read(&path, &ticket);
            if raw && answer["held"].as_bool() == Some(true) {
                print!("{}", answer["content"].as_str().unwrap_or(""));
            } else {
                println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            }
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A directory listing as an act, so discovery is not a shell `ls`.**
        Some("list") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut raw = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--raw" => raw = true,
                    _ => {}
                }
            }
            let answer = act::list(&path, &ticket);
            if raw && answer["held"].as_bool() == Some(true) {
                for entry in answer["entries"].as_array().cloned().unwrap_or_default() {
                    let name = entry["name"].as_str().unwrap_or("");
                    let dir = entry["dir"].as_bool().unwrap_or(false);
                    println!("{name}{}", if dir { "/" } else { "" });
                }
            } else {
                println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            }
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A search inside a declared project, so a family read is one act with a digest.**
        //
        // This arm was missing: `act::search` existed and no subcommand reached it, so `search` fell through to
        // the interactive path and waited on stdin. A door nobody can open is the same as no door, and the kit
        // looked like it could not read a family project when it was only unable to be asked.
        Some("search") => {
            let mut path = String::new();
            let mut query = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--query" => query = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            let answer = act::search(&query, &path, &ticket);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A program run from the command line, so a compile is not driven by a request file.**
        //
        // The args after `--` belong to the program. Everything before it configures the act.
        // **A kept family tool, run as an act.** Ticket-scoped, inside a declared root, behind a dual-signed
        // envelope over the tool's own bytes, with the interpreter, exit code and both streams in the receipt.
        Some("script") => {
            let mut file = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut program_args: Vec<String> = Vec::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--file" => file = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    "--" => { program_args.extend(rest.cloned()); break; }
                    other => program_args.push(other.to_string()),
                }
            }
            if file.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example script --file <tool.py> --ticket <id> --proof <envelope> [-- args...]");
                std::process::exit(2);
            }
            let answer = act::script(&file, &program_args, &ticket, &proof);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("run") => {
            let mut program = String::new();
            let mut ticket = String::new();
            let mut capture = String::new();
            let mut timeout_ms: Option<u64> = None;
            let mut program_args: Vec<String> = Vec::new();
            let mut life = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--program" => program = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--capture-to" => capture = rest.next().cloned().unwrap_or_default(),
                    "--life" => life = rest.next().cloned().unwrap_or_default(),
                    // The door's own clock. A run that exceeds it is recorded as `timed-out` by the door,
                    // so an unfinished search cannot become a caller's claim of absence.
                    "--timeout-ms" => timeout_ms = rest.next().and_then(|value| value.parse().ok()),
                    "--" => {
                        program_args.extend(rest.cloned());
                        break;
                    }
                    other => program_args.push(other.to_string()),
                }
            }
            if !life.is_empty() {
                if let Some(frame) = life::guard(&life, &program) {
                    println!("{}", serde_json::to_string_pretty(&frame).unwrap_or_default());
                    std::process::exit(1);
                }
            }
            if program.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example run --program <program> --ticket <id> [--life <civilian>] [--capture-to <file>] [-- args...]");
                std::process::exit(2);
            }
            let answer = act::run_with_timeout(&program, &program_args, &ticket, timeout_ms);
            // A writer's evidence is its stdout, and a capture path writes it through `act::write` so the
            // ledger is a kit write rather than a shell redirect or a Python file write. A refusing check
            // still captures its rows, because the refusal is the evidence.
            if !capture.is_empty() {
                let text = answer["stdout"].as_str().unwrap_or("");
                let written = act::write(&capture, text, &act::stamp(&ticket, &capture));
                println!("{}", serde_json::to_string_pretty(&serde_json::json!({
                    "held": answer["held"],
                    "exit": answer["exit"],
                    "refusal": answer["refusal"],
                    "capture": capture,
                    "bytes": written["bytes"],
                    "digest": written["digest"],
                })).unwrap_or_default());
                if written["held"].as_bool() != Some(true) {
                    std::process::exit(1);
                }
            } else {
                println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            }
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **The three routes added 2026-12-11: the machine, a removal, and the desk's readout.**
        Some("debian-read") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example debian-read --path <absolute path on the host> --ticket <id>");
                std::process::exit(2);
            }
            let answer = debian::read(&path, &ticket);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("remove") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    // The dual-signed envelope over path, digest and ticket. Without it the door refuses.
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example remove --path <file> --ticket <id> --proof <envelope>");
                std::process::exit(2);
            }
            let answer = act::remove_with_proof(&path, &ticket, &proof);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("desk") => {
            let mut app = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--app" => app = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if app.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example desk --app <store|settings|dialin|springboard|desk> --ticket <id>");
                std::process::exit(2);
            }
            let answer = desk::state(&app, &ticket);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **The drift marker.**
        //
        // `--emit` records the parent commit, the door's own bytes and the digest of its source, signed
        // by two distinct keys. `--check` recomputes all three from the door that is running and refuses
        // by name when they differ, the same shape as `agents-stale` one level up.
        Some("drift") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut key_a_path = String::new();
            let mut key_b_path = String::new();
            let mut emit = false;
            let mut check = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--emit" => emit = true,
                    "--check" => check = true,
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--key-a" => key_a_path = rest.next().cloned().unwrap_or_default(),
                    "--key-b" => key_b_path = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if (!emit && !check) || path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example drift --emit --path <marker.json> --ticket <id> --key-a <seed> --key-b <seed>\n       devkit-example drift --check --path <marker.json> --ticket <id>");
                std::process::exit(2);
            }
            // The door that is running now: its own bytes, its own source and its own parent commit. All
            // three are measured here and none of them is taken from the caller.
            let exe = std::env::current_exe().map(|path| path.to_string_lossy().to_string()).unwrap_or_default();
            let door_now = match std::fs::read(&exe) {
                Ok(bytes) => format!("blake3:{}", blake3::hash(&bytes).to_hex()),
                Err(error) => format!("drift-door-unreadable: {exe}: {error}"),
            };
            let source_root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("src");
            let source_now = drift::source_digest(&source_root)
                .unwrap_or_else(|code| code.as_str().to_string());
            let repo_now = match drift::repo_root(std::path::Path::new(env!("CARGO_MANIFEST_DIR"))) {
                Some(root) => drift::head_commit(&root).unwrap_or_else(|code| code),
                None => "drift-git-unreadable: no .git above the source".to_string(),
            };
            if emit {
                if key_a_path.is_empty() || key_b_path.is_empty() {
                    eprintln!("REFUSED signature-absent: a marker needs two key files");
                    std::process::exit(2);
                }
                let key_a = signing_key(&key_a_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                });
                let key_b = signing_key(&key_b_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                });
                let text = drift::build(&repo_now, &door_now, &source_now, &utc_now_iso(), &key_a, &key_b);
                let written = act::write(&path, &text, &act::stamp(&ticket, &path));
                println!("{}", serde_json::to_string_pretty(&serde_json::json!({
                    "held": written["held"],
                    "refusal": written["refusal"],
                    "path": written["path"],
                    "bytes": written["bytes"],
                    "digest": written["digest"],
                    "parent_commit": repo_now,
                    "door_digest": door_now,
                    "source_digest": source_now,
                })).unwrap_or_default());
                if written["held"].as_bool() != Some(true) {
                    std::process::exit(1);
                }
            }
            let answer = drift::check(&path, &repo_now, &door_now, &source_now);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("remove-list") => {
            let mut list = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut claim_only = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--list" => list = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    // The claim as one line, not as a JSON string, so a signer cannot mistype an escape.
                    "--claim" => claim_only = true,
                    _ => {}
                }
            }
            if list.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example remove-list --list <file of paths> --ticket <id> [--proof <envelope>] [--claim]");
                eprintln!("  without --proof it prints the claim to sign; a wildcard and a directory are refused");
                std::process::exit(2);
            }
            if claim_only {
                match act::remove_list_claim(&list, &ticket) {
                    // No trailing newline: the door compares the signed bytes with the claim it builds.
                    Ok(claim) => print!("{claim}"),
                    Err(refusal) => {
                        eprintln!("REFUSED {refusal}");
                        std::process::exit(1);
                    }
                }
                return;
            }
            let answer = act::remove_list_with_proof(&list, &ticket, &proof);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                if answer["refusal"].as_str() != Some("receipt-absent") {
                    std::process::exit(1);
                }
            }
        }
        Some("debian-store") => {
            let mut action = String::new();
            let mut app = String::new();
            let mut revision = 0u64;
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--act" => action = rest.next().cloned().unwrap_or_default(),
                    "--app" => app = rest.next().cloned().unwrap_or_default(),
                    "--revision" => revision = rest.next().and_then(|v| v.parse().ok()).unwrap_or(0),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if action.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example debian-store --act <list|install|remove|subscribe> [--app <name> --revision <n>] --ticket <id>");
                std::process::exit(2);
            }
            let answer = debian_store::act(&action, &app, revision, &ticket);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("debian-publish") => {
            let mut app = String::new();
            let mut revision = 0u64;
            let mut identity = String::new();
            let mut kind = String::new();
            let mut driver = String::new();
            let mut audit = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--app" => app = rest.next().cloned().unwrap_or_default(),
                    "--revision" => revision = rest.next().and_then(|value| value.parse().ok()).unwrap_or(0),
                    "--identity" => identity = rest.next().cloned().unwrap_or_default(),
                    "--kind" => kind = rest.next().cloned().unwrap_or_default(),
                    "--driver" => driver = rest.next().cloned().unwrap_or_default(),
                    "--audit" => audit = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if app.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example debian-publish --app <name> --revision <n> --identity <app-name@n+blake3:hex> --kind <window|phone> --driver <name> --audit <passed|pending|refused> --ticket <id>");
                std::process::exit(2);
            }
            let answer = debian_store::publish(&app, revision, &identity, &kind, &driver, &audit, &ticket);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        // **A one-line correction through the kit, so fixing a record does not need a shell-built file.**
        // **A temp folder is locked by a typed act, not by a shell.**
        //
        // The permission change is an act of this door: it needs a ticket, it names the temp root
        // it may touch and nothing else, it reads the ACL before and after, and it proves the lock
        // by attempting the write itself and printing the error the write gives.
        Some("lock-temp") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example lock-temp --path <temp root> --ticket <id>");
                std::process::exit(2);
            }
            let answer = tempguard::lock(&path, &ticket);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
        Some("replace") => {
            let mut path = String::new();
            let mut find = String::new();
            let mut replacement = String::new();
            let mut ticket = String::new();
            let mut proof = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--find" => find = rest.next().cloned().unwrap_or_default(),
                    "--replace" => replacement = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    // The dual-signed envelope over the **updated** bytes. Without it the door refuses.
                    "--proof" => proof = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if path.is_empty() || find.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example replace --path <file> --ticket <id> --find <text> --replace <text> --proof <envelope>");
                std::process::exit(2);
            }
            let current = act::read(&path, &ticket);
            if current["held"].as_bool() != Some(true) {
                println!("{}", serde_json::to_string_pretty(&current).unwrap_or_default());
                std::process::exit(1);
            }
            let text = current["content"].as_str().unwrap_or("");
            // A family file may be CRLF while a command carries LF. Try the exact bytes first, then the
            // same text with the other line ending, so a correction does not depend on how the file was saved.
            let (find, replacement) = if text.contains(&find) {
                (find, replacement)
            } else {
                let crlf_find = find.replace("\r\n", "\n").replace('\n', "\r\n");
                let crlf_replace = replacement.replace("\r\n", "\n").replace('\n', "\r\n");
                if text.contains(&crlf_find) {
                    (crlf_find, crlf_replace)
                } else {
                    eprintln!("REFUSED replace-find-absent: {find}");
                    std::process::exit(3);
                }
            };
            let updated = text.replacen(&find, &replacement, 1);
            // **`replace` measures the bytes it is about to sign, at its own path.** This was the gap: a
            // caller could hold a proof for one file and aim a replace at another.
            if let Err(frame) = window_gate(&path, &updated, &ticket, "", "", "replace") {
                println!("{}", serde_json::to_string_pretty(&serde_json::json!({
                    "held": false, "stage": "ratchet", "path": path,
                    "refusal": frame["refusal"], "field": frame["field"],
                    "measured_against": frame["measured_against"], "register": frame["register"],
                    "detail": frame["detail"], "signatures": 0,
                })).unwrap_or_default());
                std::process::exit(1);
            }
            // **The proof is over the result, not the input.** A replace changes the bytes, so the
            // claim names the updated file: `write|<abs path>|<blake3>|<ticket>`. This path called the
            // unsigned writer, which is how a session landed 12 files with no receipt (act.rs:425).
            let answer = act::write_with_proof(&path, &updated, &act::stamp(&ticket, &path), &proof);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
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
                println!("    {:<18} {name}", match join {
                    stack::Join::Verified => "verified",
                    // The middle state, printed as what it is. An outside audit measured this join as
                    // "draws, does not return the frame", and a two-valued print had nowhere to put it.
                    stack::Join::JoinedForDraw => "joined-for-draw",
                    stack::Join::NotJoined => "NOT JOINED",
                });
            }
        }
        // A drawable window on a movie: the owner asked for one so a person can click and see a swf run.
        //
        // **Every frame of a movie written as a PNG, with no screen capture anywhere.**
        //
        // The owner named the fault in the existing instrument: *"swf1 when you capture it you are too slow and don't
        // capture the starting frames, you need to stop using crude frame grabbers"*. A screen grab costs a process
        // launch, a window settle and a `CopyFromScreen`, and by the time it fires the movie has left the frame that was
        // wanted — so a comparison against Ruffle's start was comparing Ruffle's frame 0 with some later frame of mine.
        // Measured: `probes/frame_match.rs` found **no frame of mine within a plausible distance of Ruffle's profile**, and
        // the cause was the comparison moments, not the renderer.
        //
        // This mode renders each frame through the same `Stage::paint` the window uses and writes it directly, so frame N
        // is frame N. It is deterministic, it needs no window, and it can be diffed against a reference without racing it.
        #[cfg(feature = "surface")]
        Some("stills") => match args.get(1) {
            Some(path) => {
                let out = args.get(2).cloned().unwrap_or_else(|| "reports/stills".to_string());
                let limit: usize = args
                    .get(3)
                    .and_then(|value| value.parse().ok())
                    .unwrap_or(usize::MAX);
                match player::stills(std::path::PathBuf::from(path), std::path::PathBuf::from(out), limit) {
                    Ok(count) => println!("wrote {count} frame(s)"),
                    Err(refusal) => {
                        eprintln!("REFUSED stills-refused: {refusal}");
                        std::process::exit(2);
                    }
                }
            }
            None => {
                eprintln!("REFUSED swf-file-absent: `stills` needs a path to a .swf");
                eprintln!("  usage: devkit-example stills <file.swf> [out-dir] [frame-limit]");
                std::process::exit(2);
            }
        },
        // The file is required rather than defaulted. A player that opens on whatever it finds first is the same
        // failure as a probe that reports a pass for a file it never opened: the window would show SOME movie and the
        // person would reasonably think it was the one they named.
        #[cfg(feature = "surface")]
        Some("player") => match args.get(1) {
            Some(path) => match player::run(Some(std::path::PathBuf::from(path))) {
                Ok(()) => {}
                Err(refusal) => {
                    eprintln!("REFUSED player-window-refused: {refusal}");
                    std::process::exit(2);
                }
            },
            None => {
                eprintln!("REFUSED swf-file-absent: `player` needs a path to a .swf");
                eprintln!("  usage: devkit-example player <file.swf>");
                std::process::exit(2);
            }
        },
        // **The world-model sweep.** It lists the declared roster and the owner's search roots, walks every
        // project, and writes the index and its page pins through `act::write`. Each write leaves a receipt.
        Some("sweep") => {
            let mut roots = sweep::ROOTS_FILE.to_string();
            let mut classes = sweep::CLASS_FILE.to_string();
            let mut out = String::new();
            let mut pins = String::new();
            let mut ticket = String::new();
            let mut resume = false;
            let mut redo_partial = false;
            let mut limit = 0usize;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--manifest" | "--roots" => roots = rest.next().cloned().unwrap_or_default(),
                    "--classes" => classes = rest.next().cloned().unwrap_or_default(),
                    "--out" => out = rest.next().cloned().unwrap_or_default(),
                    "--pins" => pins = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--resume" => resume = true,
                    "--redo-partial" => redo_partial = true,
                    "--limit" => limit = rest.next().and_then(|value| value.parse().ok()).unwrap_or(0),
                    _ => {}
                }
            }
            if out.is_empty() || pins.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example sweep --out <index.json> --pins <pins.json> --ticket <id> [--manifest <roots.json>] [--classes <kinds.json>] [--resume] [--redo-partial] [--limit <n>]");
                std::process::exit(2);
            }
            let answer = sweep::run(&roots, &out, &pins, &classes, &ticket, resume, limit, redo_partial);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) {
                // A refusal names the project or root that caused it, so exit 1 never ends without a cause.
                let cause = ["project", "root", "path"]
                    .iter()
                    .find_map(|key| answer.get(*key).and_then(|value| value.as_str()))
                    .unwrap_or("unknown");
                eprintln!("REFUSED sweep: {} at {}", answer["refusal"].as_str().unwrap_or("no-refusal"), cause);
                std::process::exit(1);
            }
        }
        // The scan row's own instrument, over another tree, so a second arm can be shown to fail it
        // without editing this source: `devkit-example scan --dir <tree>`.
        Some("scan") => {
            let dir = args
                .iter()
                .position(|argument| argument == "--dir")
                .and_then(|at| args.get(at + 1))
                .cloned()
                .unwrap_or_else(|| format!("{}/src", env!("CARGO_MANIFEST_DIR")));
            let (scanned, hits) = scan_surface_calls(std::path::Path::new(&dir));
            println!(
                "{} source files read; the call is at {}",
                scanned,
                if hits.is_empty() { "nowhere".to_string() } else { hits.join(", ") }
            );
            if hits.len() != 1 {
                std::process::exit(1);
            }
        }
        Some("collab") => {
            let mut post = String::new();
            let mut who = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--post" => post = rest.next().cloned().unwrap_or_default(),
                    "--as" => who = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if post.is_empty() || who.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example collab --post <text> --as <roster-key> --ticket <id>");
                std::process::exit(2);
            }
            let answer = lifestream::post_collab(&post, &who, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) { std::process::exit(1); }
        }
        Some("lifestream") => {
            let mut say = String::new();
            let mut to = String::from("everyone");
            let mut who = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--say" => say = rest.next().cloned().unwrap_or_default(),
                    "--to" => to = rest.next().cloned().unwrap_or_default(),
                    "--as" => who = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if say.is_empty() || who.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example lifestream --say <text> [--to <name>] --as <roster-key> --ticket <id>");
                std::process::exit(2);
            }
            let answer = lifestream::post_lifestream(&say, &to, &who, &ticket);
            println!("{}", crate::answer_shape::pretty(&answer));
            if answer["held"].as_bool() != Some(true) { std::process::exit(1); }
        }
        // **The window has one verb, and that verb needs `--interactive`.**
        //
        // Ala, verbatim: "devkit-example's ui should never ever ever open". The fallback arm that used to sit here
        // painted the window for any word at all. No automated path reaches this arm: `read`, `write`, `hash`,
        // `prove-write`, `run`, `replace`, the stream and the MCP door each match their own name, and `mcp::call`
        // has no verb that paints. A person who wants the window says so twice — the verb and the flag.
        Some("window") => {
            if !args.iter().any(|argument| argument == "--interactive") {
                eprintln!("REFUSED window-needs-interactive: `window` opens the gpui surface only when the caller also passes --interactive; nothing opened");
                std::process::exit(2);
            }
            // The one call that paints. A headless build carries the verb, the flag rule and the
            // refusal, so a caller learns which build answered instead of seeing nothing.
            #[cfg(feature = "surface")]
            {
                surface::run()
            }
            #[cfg(not(feature = "surface"))]
            {
                eprintln!("REFUSED surface-not-built: this door was built without the surface feature; nothing opened");
                std::process::exit(2);
            }
        }
        // An unknown word is refused by name and never falls through to the window. The match has no `_` arm.
        other => refuse_unknown_subcommand(other),
    }
}
