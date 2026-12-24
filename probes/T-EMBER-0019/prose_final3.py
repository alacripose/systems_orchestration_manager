import hashlib, importlib.util, json, pathlib, subprocess
OFF = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager")
HERE = OFF / "probes/T-EMBER-0019"
WT = OFF / "lives/ember/t-ember-0019-scope"
GATE = pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec = importlib.util.spec_from_file_location("g", GATE); gm = importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
names = ["final-ticket.md", "final-notes3.md", "final-record.md", "pr-body.md"]
out = []
for name in names:
    p = HERE / name
    if not p.is_file(): continue
    raw = p.read_text(encoding="utf-8")
    after = gm.rewrite(raw)["after"]
    changed = after != raw
    if changed: p.write_text(after, encoding="utf-8")
    seen, counted, read = gm.scan_file(p)
    details = [[n, code, detail] for n, code, detail in seen]
    cmd = ["/usr/bin/python3", str(WT / "tools/prose_check.py"), "--baseline", str(WT / "probes/T-EMBER-0011/baseline.json"), "--paths", str(p)]
    r = subprocess.run(cmd, cwd=str(WT), capture_output=True, text=True)
    text = r.stdout
    try: gd = json.loads(text)
    except Exception:
        idx = text.find("\n{\n"); gd = json.loads(text[idx + 1:]) if idx >= 0 else {"raw": text[:500]}
    out.append({"file": name, "changed": changed, "bytes": len(after.encode("utf-8")), "details": details, "gate_sha256": hashlib.sha256(GATE.read_bytes()).hexdigest(), "gate_exit": r.returncode, "gate_stdout": r.stdout, "gate_stderr": r.stderr})
    print(json.dumps({"file": name, "changed": changed, "bytes": len(after.encode("utf-8")), "details": details, "gate_exit": r.returncode, "findings": gd.get("findings"), "state": gd.get("state"), "new_entries": len(gd.get("new_entries", [])), "higher": len(gd.get("higher", [])), "prose_files": gd.get("prose_files"), "prose_strings": gd.get("prose_strings")}))
(HERE / "prose-final4.out").write_text(json.dumps(out, indent=1), encoding="utf-8")
