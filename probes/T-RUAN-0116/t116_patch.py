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
        _ => None,
    }
}

'''

CALL = '''    if let Some(refusal) = windows_read_only_refusal(&base, args) {
        return json!({ "held": false, "refusal": refusal });
    }
'''

FLAG_ANCHOR = r"""        if argument.contains('/') || argument.contains('\\')
            || argument.starts_with('.') || Path::new(argument).is_absolute() {
            fragments.push(argument);
        }"""

FLAG_REPLACEMENT = r"""        let windows_style_flag = matches!(base.as_str(),
            "wevtutil" | "wevtutil.exe" | "reg" | "reg.exe" | "powercfg" | "powercfg.exe")
            && argument.starts_with('/')
            && !argument[1..].contains('/')
            && !argument[1..].contains('\\');
        if !windows_style_flag && (argument.contains('/') || argument.contains('\\')
            || argument.starts_with('.') || Path::new(argument).is_absolute()) {
            fragments.push(argument);
        }"""

ROWS = [
    {
        "bytes": 299008,
        "digest": "blake3:0962a12b1b09930c4235be9fd9c59b8073e3e250a90117d1c859c5611660bf62",
        "name": "wevtutil.exe",
        "path": "C:/Windows/System32/wevtutil.exe",
        "project": "systems_orchestration_manager",
        "purpose": "reads event logs for ticket T-RUAN-0116",
    },
    {
        "bytes": 110592,
        "digest": "blake3:0147fd7554ef9ce113fd6baa6e1fe7e4c1f3cafd09d0fccc1035baea1a1cf248",
        "name": "reg.exe",
        "path": "C:/Windows/System32/reg.exe",
        "project": "systems_orchestration_manager",
        "purpose": "reads desktop values and policy for ticket T-RUAN-0116",
    },
    {
        "bytes": 131072,
        "digest": "blake3:ec4a7bd45e9b98834737bb78c98e4b3499b28f2f6b1473bf37771c27e2ee9261",
        "name": "powercfg.exe",
        "path": "C:/Windows/System32/powercfg.exe",
        "project": "systems_orchestration_manager",
        "purpose": "reads power schemes and timeouts for ticket T-RUAN-0116",
    },
]

if mode == "patch":
    source = wt / "orchestration-devkit/src/act.rs"
    old = source.read_bytes().decode("utf-8")
    if "fn windows_read_only_refusal(" in old:
        raise SystemExit("helper already present")
    anchor_fn = "pub fn run_with_timeout(program: &str, args: &[String], ticket: &str, timeout_ms: Option<u64>) -> Value {"
    if old.count(anchor_fn) != 1:
        raise SystemExit("helper anchor count %d" % old.count(anchor_fn))
    new = old.replace(anchor_fn, HELPER + anchor_fn, 1)
    anchor_call = "        .to_lowercase();\n    // The build driver is on this list"
    if new.count(anchor_call) != 1:
        raise SystemExit("call anchor count %d" % new.count(anchor_call))
    new = new.replace(anchor_call, "        .to_lowercase();\n" + CALL + "    // The build driver is on this list", 1)
    if "if let Some(refusal) = windows_read_only_refusal(&base, args)" not in new:
        raise SystemExit("call missing")
    if new.count(FLAG_ANCHOR) != 1:
        raise SystemExit("flag anchor count %d" % new.count(FLAG_ANCHOR))
    new = new.replace(FLAG_ANCHOR, FLAG_REPLACEMENT, 1)
    if "let windows_style_flag =" not in new:
        raise SystemExit("flag replacement missing")
    source.write_bytes(new.encode("utf-8"))

    programs = wt / "orchestration-devkit/scope/programs.json"
    before = programs.read_bytes()
    data = json.loads(before.decode("utf-8"))
    if data.get("schema") != "popit.devkit-programs/1":
        raise SystemExit("unexpected programs schema")
    for row in ROWS:
        if any(item.get("project") == row["project"] and item.get("name") == row["name"] for item in data["programs"]):
            raise SystemExit("row already present: " + row["name"])
    data["programs"].extend(ROWS)
    after = (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")
    programs.write_bytes(after)

    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {
            "path": str(source.relative_to(base)).replace("\\", "/"),
            "before_digest": digest(old.encode("utf-8")),
            "after_digest": digest(new.encode("utf-8")),
            "bytes": len(new.encode("utf-8")),
        },
        "programs": {
            "path": str(programs.relative_to(base)).replace("\\", "/"),
            "before_digest": digest(before),
            "after_digest": digest(after),
            "count_before": len(data["programs"]) - len(ROWS),
            "count_after": len(data["programs"]),
        },
        "held": True,
    }
    (lane / "evidence/patch-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "root_scope":
    source = wt / "orchestration-devkit/scope/programs.json"
    target = base / "orchestration-devkit/scope/programs.json"
    data = source.read_bytes()
    target.write_bytes(data)
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": str(source.relative_to(base)).replace("\\", "/"),
        "target": str(target.relative_to(base)).replace("\\", "/"),
        "digest": digest(data),
        "match": target.read_bytes() == data,
    }
    out["held"] = out["match"]
    (lane / "evidence/root-scope-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
