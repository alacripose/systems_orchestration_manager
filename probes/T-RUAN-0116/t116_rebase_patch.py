import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0116"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"


def digest(data):
    return "blake3:" + blake3.blake3(data).hexdigest()


HELPER = r'''/// Refuse the non-read verbs of the declared Windows read-only programs by name, before a program starts.
/// Each refusal carries its own name and no body. The read verbs are the only verbs that pass this guard.
fn windows_read_only_refusal(base: &str, args: &[String]) -> Option<String> {
    let first_positional = |args: &[String]| -> String {
        args.iter()
            .find(|argument| !argument.starts_with('/') && !argument.starts_with('-'))
            .map(|argument| argument.to_ascii_lowercase())
            .unwrap_or_default()
    };
    match base {
        "wevtutil" | "wevtutil.exe" => {
            let verb = first_positional(args);
            if ["qe", "gl", "gli", "el", "ep", "gp"].contains(&verb.as_str()) || verb.is_empty() {
                return None;
            }
            Some(format!("wevtutil-{verb}-refused"))
        }
        "reg" | "reg.exe" => {
            let verb = first_positional(args);
            if ["query", "compare"].contains(&verb.as_str()) || verb.is_empty() {
                return None;
            }
            Some(format!("reg-{verb}-refused"))
        }
        "powercfg" | "powercfg.exe" => {
            let Some(first) = args.first() else { return None; };
            let verb = first.trim_start_matches(|c| c == '/' || c == '-').to_ascii_lowercase();
            if ["query", "q", "list", "l", "getactivescheme"].contains(&verb.as_str()) || verb.is_empty() {
                return None;
            }
            Some(format!("powercfg-{verb}-refused"))
        }
        "auditpol" | "auditpol.exe" => {
            let Some(first) = args.first() else { return None; };
            let verb = first.trim_start_matches(|c| c == '/' || c == '-').to_ascii_lowercase();
            if ["get", "list", "help", "?"].contains(&verb.as_str()) || verb.is_empty() {
                return None;
            }
            Some(format!("auditpol-{verb}-refused"))
        }
        _ => None,
    }
}

'''

FLAG_OLD = r'''        let windows_style_flag = matches!(base.as_str(),
            "wevtutil" | "wevtutil.exe" | "reg" | "reg.exe" | "powercfg" | "powercfg.exe")
            && argument.starts_with('/')
            && !argument[1..].contains('/')
            && !argument[1..].contains('\\');'''

FLAG_NEW = r'''        let auditpol_category = matches!(base.as_str(), "auditpol" | "auditpol.exe")
            && argument.starts_with("/category:")
            && !argument.contains("..")
            && !argument.contains('\\');
        let windows_style_flag = (matches!(base.as_str(),
            "wevtutil" | "wevtutil.exe" | "reg" | "reg.exe" | "powercfg" | "powercfg.exe")
            && argument.starts_with('/')
            && !argument[1..].contains('/')
            && !argument[1..].contains('\\'))
            || auditpol_category;'''

AUDITPOL_ROW = {
    "bytes": 61440,
    "digest": "blake3:f72e32ce0498ec61f53a89e2566d2f594cf218447f4f38311f4cbd9145110308",
    "name": "auditpol.exe",
    "path": "C:/Windows/System32/auditpol.exe",
    "project": "systems_orchestration_manager",
    "purpose": "reads audit policy for ticket T-RUAN-0116",
}

if mode == "patch":
    source = wt / "orchestration-devkit/src/act.rs"
    old = source.read_text(encoding="utf-8")
    if "fn windows_read_only_refusal(" in old:
        raise SystemExit("helper already present")
    eol = "\r\n" if "\r\n" in old else "\n"
    helper = HELPER.replace("\n", eol)
    flag_old = FLAG_OLD.replace("\n", eol)
    flag_new = FLAG_NEW.replace("\n", eol)
    anchor_fn = "pub fn run_with_timeout(program: &str, args: &[String], ticket: &str, timeout_ms: Option<u64>) -> Value {"
    if old.count(anchor_fn) != 1:
        raise SystemExit("helper anchor count %d" % old.count(anchor_fn))
    new = old.replace(anchor_fn, helper + anchor_fn, 1)
    if "if let Some(refusal) = windows_read_only_refusal(&base, args)" not in new:
        raise SystemExit("call missing")
    if new.count(flag_old) != 1:
        raise SystemExit("flag anchor count %d" % new.count(flag_old))
    new = new.replace(flag_old, flag_new, 1)
    if "let auditpol_category =" not in new:
        raise SystemExit("flag replacement missing")
    source.write_bytes(new.encode("utf-8"))

    programs = wt / "orchestration-devkit/scope/programs.json"
    before = programs.read_bytes()
    data = json.loads(before.decode("utf-8"))
    if data.get("schema") != "popit.devkit-programs/1":
        raise SystemExit("unexpected programs schema")
    if any(item.get("project") == AUDITPOL_ROW["project"] and item.get("name") == AUDITPOL_ROW["name"] for item in data["programs"]):
        raise SystemExit("auditpol row already present")
    data["programs"].append(AUDITPOL_ROW)
    after = (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")
    programs.write_bytes(after)

    root_scope = base / "orchestration-devkit/scope/programs.json"
    root_scope.write_bytes(after)

    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {
            "path": str(source.relative_to(base)).replace("\\", "/"),
            "before_digest": digest(old.encode("utf-8")),
            "after_digest": digest(new.encode("utf-8")),
            "bytes": len(new.encode("utf-8")),
            "helper_restored": True,
            "auditpol_arm": True,
            "auditpol_category_flag": True,
        },
        "programs": {
            "path": str(programs.relative_to(base)).replace("\\", "/"),
            "before_digest": digest(before),
            "after_digest": digest(after),
            "count_before": len(data["programs"]) - 1,
            "count_after": len(data["programs"]),
        },
        "root_scope": {
            "path": str(root_scope.relative_to(base)).replace("\\", "/"),
            "digest": digest(root_scope.read_bytes()),
            "match": root_scope.read_bytes() == after,
        },
        "held": True,
    }
    (lane / "evidence/patch-rebase-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "measure_auditpol":
    path = Path("/mnt/c/Windows/System32/auditpol.exe")
    data = path.read_bytes()
    out = {
        "ticket": "T-RUAN-0116",
        "name": "auditpol.exe",
        "windows_path": "C:/Windows/System32/auditpol.exe",
        "bytes": len(data),
        "digest": digest(data),
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "held": True,
    }
    (lane / "evidence/auditpol-measure-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
