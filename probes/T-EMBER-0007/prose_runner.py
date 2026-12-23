from __future__ import annotations
import json, os, pathlib, shutil, subprocess, sys
sys.path.insert(0, "/mnt/f/Documents/prose-fundamentals/tools")
from blake3_pure import blake3
OFFICE = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager")
WT = OFFICE / "lives/ember/lifestream-restore"
GATE = pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
PIN = "blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a"
def bd(b): return "blake3:" + blake3(b).hexdigest()
def df(p): return bd(pathlib.Path(p).read_bytes())
def resolve(raw):
    s = raw.replace("\\\\", "/")
    if s.lower().startswith("f:/"): return pathlib.Path("/mnt/f/" + s[3:])
    if s.lower().startswith("/mnt/f/"): return pathlib.Path(s)
    p = pathlib.Path(s)
    if p.is_absolute(): return p
    w = WT / s
    return w if (w.exists() or not (OFFICE / s).exists()) else OFFICE / s
def args(argv):
    o = {"ticket": None, "run": None, "receipt": None, "floor": 1, "files": []}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--ticket", "--run", "--receipt", "--file") and i + 1 < len(argv):
            if a == "--file": o["files"].append(argv[i + 1])
            else: o[a[2:]] = argv[i + 1]
            i += 2
        elif a == "--floor" and i + 1 < len(argv):
            o["floor"] = int(argv[i + 1]); i += 2
        else:
            raise SystemExit("unknown option: " + a)
    return o
def head():
    try:
        r = subprocess.run(["git", "-C", str(WT), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=15)
        if r.returncode == 0 and len(r.stdout.strip()) == 40: return r.stdout.strip()
    except Exception: pass
    try:
        g = WT / ".git"
        gt = g.read_text(encoding="utf-8").strip().split(":", 1)[1].strip() if g.is_file() else ""
        gd = pathlib.Path("/mnt/f/" + gt[3:]) if gt.lower().startswith("f:/") else (pathlib.Path(gt) if gt else g)
        h = (gd / "HEAD").read_text(encoding="utf-8").strip()
        if h.startswith("ref: "):
            ref = h[5:].strip()
            for b in (gd, gd / ".." / ".."):
                f = b / ref
                if f.exists(): return f.read_text(encoding="utf-8").strip()
            pr = gd / "packed-refs"
            if pr.exists():
                for line in pr.read_text(encoding="utf-8").splitlines():
                    if line.endswith(" " + ref): return line.split()[0]
        elif len(h) == 40: return h
    except Exception: pass
    return ""
def ticket_path(tid):
    w = WT / "tickets" / (tid + ".md")
    return w if w.exists() else OFFICE / "tickets" / (tid + ".md")
def main():
    a = args(sys.argv[1:])
    tid, run, rpath = a["ticket"], a["run"], a["receipt"]
    prog = pathlib.Path(__file__).resolve()
    pd = df(prog)
    fail = []
    if not tid: fail.append("ticket:missing")
    if not run: fail.append("run:missing")
    if not rpath: fail.append("receipt:missing")
    if not a["files"]: fail.append("files:empty")
    gd = df(GATE) if GATE.exists() else "missing"
    if gd != PIN: fail.append("pin:moved:" + gd)
    claim, rdig, receipt = "", "", None
    if rpath:
        rp = resolve(rpath)
        try:
            rb = rp.read_bytes(); rdig = bd(rb); receipt = json.loads(rb.decode("utf-8"))
        except Exception: fail.append("receipt:unreadable")
    if receipt:
        claim = str(receipt.get("claim") or "")
        if len(receipt.get("signers") or []) < 2: fail.append("receipt:signers")
        if not claim: fail.append("receipt:claim-missing")
    claim_files = {}
    parts = claim.split("|") if claim else []
    if parts:
        if len(parts) < 5 or parts[0] != "prose-run": fail.append("claim:shape")
        else:
            exp = str(prog.as_posix()).replace("/mnt/f/", "F:/")
            if parts[1].replace("\\\\", "/").lower() != exp.lower(): fail.append("claim:program-path")
            if parts[2] != pd: fail.append("claim:program-digest")
            if tid and parts[3] != tid: fail.append("claim:ticket")
            if run and parts[4] != run: fail.append("claim:run")
            for it in parts[5:]:
                if "=" not in it: fail.append("claim:file-field"); continue
                k, v = it.rsplit("=", 1); claim_files[k] = v
    given = {}
    for raw in a["files"]:
        fp = resolve(raw)
        if not fp.exists(): fail.append("file:" + raw + ":missing"); continue
        given[raw] = (str(fp), df(fp))
    if claim_files:
        for k, (_, d) in given.items():
            if k not in claim_files: fail.append("file:" + k + ":not-in-claim")
            elif claim_files[k] != d: fail.append("file:" + k + ":digest-moved")
        for k in claim_files:
            if k not in given: fail.append("claim:" + k + ":not-in-list")
    tp = ticket_path(tid) if tid else OFFICE / "tickets" / "missing.md"
    res = tp.parent / (str(tid or "missing") + "." + str(run or "norun") + ".result.json")
    if res.exists(): fail.append("result:exists:" + res.name)
    if rdig and tid:
        for old in tp.parent.glob(str(tid) + ".*.result.json"):
            try:
                if json.loads(old.read_text(encoding="utf-8")).get("receipt_digest") == rdig: fail.append("receipt:reused:" + old.name)
            except Exception: pass
    base = {"ticket": tid, "run": run, "program_digest": pd, "pin": PIN, "receipt_digest": rdig, "claim": claim}
    if fail:
        out = dict(base); out.update({"state": "refused", "findings": 0, "files_walked": 0, "prose_strings_read": 0, "floor": a["floor"], "gate_digest": "", "head_at_run_time": head(), "files": {}, "failed_fields": fail})
        if not res.exists() and tp.parent.exists(): res.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2, sort_keys=True)); return 1
    changed = []
    for k, (fp, _) in given.items():
        r = subprocess.run([sys.executable, str(GATE), "--rewrite", fp], capture_output=True, text=True, timeout=120)
        try: w = json.loads(r.stdout) if r.returncode == 0 else {}
        except Exception: w = {}
        if r.returncode != 0 or "changed" not in w: fail.append("writer:" + k)
        elif w["changed"]:
            pathlib.Path(fp).write_text(w["after"], encoding="utf-8"); changed.append(k)
    stage = WT / "probes/T-EMBER-0007/stage" / run
    report = {}; gdig = ""
    if not fail:
        if stage.exists(): fail.append("stage:exists:" + run)
        else:
            for k, (fp, _) in given.items():
                rel = pathlib.Path(k.replace("\\\\", "/"))
                if k.lower().startswith("f:/") or rel.is_absolute(): rel = pathlib.Path(rel.name)
                dst = stage / rel; dst.parent.mkdir(parents=True, exist_ok=True); dst.write_bytes(pathlib.Path(fp).read_bytes())
            env = dict(os.environ); env["GIT_CEILING_DIRECTORIES"] = str(stage.parent.resolve())
            r = subprocess.run([sys.executable, str(GATE), "--root", str(stage), "--floor", str(a["floor"])], capture_output=True, text=True, timeout=300, env=env)
            gdig = bd(r.stdout.encode("utf-8"))
            try: report = json.loads(r.stdout)
            except Exception: fail.append("gate:output")
            shutil.rmtree(stage, ignore_errors=True)
            if report.get("state") != "pass": fail.append("gate:state:" + str(report.get("state", "missing"))); fail.append("gate:findings:" + str(report.get("findings", 0)))
    out = dict(base)
    out.update({"state": "pass" if not fail else "refused", "findings": report.get("findings", 0), "files_walked": report.get("files", 0), "prose_strings_read": report.get("prose_strings", 0), "floor": report.get("floor", a["floor"]), "gate_digest": gdig, "head_at_run_time": head(), "files": {k: v[1] for k, v in given.items()}, "writer_changed": changed, "failed_fields": fail, "gate": report, "result_claim": "prose-run-result|" + str(res.as_posix()).replace("/mnt/f/", "F:/") + "|" + pd + "|" + str(tid) + "|" + str(run) + "|" + "|".join(k + "=" + v[1] for k, v in sorted(given.items()))})
    res.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True)); return 0 if out["state"] == "pass" else 1
if __name__ == "__main__":
    raise SystemExit(main())
