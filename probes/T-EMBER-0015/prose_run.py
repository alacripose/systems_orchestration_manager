import hashlib, importlib.util, json, pathlib, subprocess, sys
HERE=pathlib.Path(__file__).resolve().parent
WT=HERE.parents[1]
GATE=pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec=importlib.util.spec_from_file_location("g",GATE); gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
NOTES=["docs/ember/2026-12-24-paragraph-budget-recipe.md","docs/ember/2026-12-24-mixed-split-guard-note.md"]
writer=[]
for rel in NOTES:
    p=WT/rel
    raw=p.read_text(encoding="utf-8")
    after=gm.rewrite(raw)["after"]
    changed=after!=raw
    if changed: p.write_text(after,encoding="utf-8")
    writer.append({"file":rel,"changed":changed,"bytes":len(after.encode("utf-8"))})
src=WT/"probes/T-EMBER-0011/stream-8790.log"
dst=WT/"docs/ember/2026-12-24-paragraph-budget-stream.log"
if src.is_file(): dst.write_text(src.read_text(encoding="utf-8"),encoding="utf-8")
gate_sha=hashlib.sha256(GATE.read_bytes()).hexdigest()
cmd=["/usr/bin/python3",str(WT/"tools/prose_check.py"),"--baseline",str(WT/"probes/T-EMBER-0011/baseline.json")]
cmd += ["--paths"] + NOTES
r=subprocess.run(cmd,cwd=str(WT),capture_output=True,text=True)
out={"ticket":"T-EMBER-0015","writer":writer,"gate_sha256":gate_sha,"gate_exit":r.returncode,"gate_stdout":r.stdout,"gate_stderr":r.stderr,"log_copy":"docs/ember/2026-12-24-paragraph-budget-stream.log","log_bytes":len(dst.read_bytes()) if dst.is_file() else 0}
(HERE/"prose_run.json").write_text(json.dumps(out,indent=1),encoding="utf-8")
print(json.dumps(out,indent=1))
