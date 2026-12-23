import collections, importlib.util, json, pathlib
OFF=pathlib.Path("/mnt/f/Documents/systems_orchestration_manager")
WT=OFF/"lives/ember/lifestream-restore"; TARGET=OFF/"lives/ember/t-ember-0011"
RUN=WT/"probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-3ca898b6f07d.json"
BASE=TARGET/"probes/T-EMBER-0011/baseline.json"
GATE=pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec=importlib.util.spec_from_file_location("g",GATE); gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
class FP:
    suffix=".md"; name="x.md"; stem="x"
    def __init__(self,t,rel):
        self.t=t; pp=pathlib.PurePosixPath(rel); self.suffix=pp.suffix or ".md"; self.name=pp.name; self.stem=pp.stem; self.parts=pp.parts
    def read_text(self,encoding=None,errors=None): return self.t
def norm(code):
    if code.startswith("sentence-budget"): return "sentence-budget"
    if code.startswith("paragraph-budget"): return "paragraph-budget"
    if code.startswith("word:"): return "word-choice"
    return code
def scan_text(t,rel):
    after=gm.rewrite(t)["after"]
    found,counted,read=gm.scan_file(FP(after,rel))
    c=collections.Counter()
    for number,code,detail in found: c[norm(code)]+=1
    return c
run=json.loads(RUN.read_text(encoding="utf-8"))
if BASE.exists():
    base=json.loads(BASE.read_text(encoding="utf-8"))["files"]
else:
    base=run.get("file_rule_counts") or {}
    BASE.parent.mkdir(parents=True,exist_ok=True)
    BASE.write_text(json.dumps({"ticket":"T-EMBER-0011","branch":run["branch"],"head":run["head"],"gate_digest":run["gate_digest"],"files":base},indent=1,sort_keys=True)+chr(10),encoding="utf-8")
higher=[]; new=[]; scanned=0; after_totals=collections.Counter(); before_totals=collections.Counter()
for rel in sorted(base):
    p=TARGET/rel
    if not p.exists(): continue
    scanned+=1
    cur=scan_text(p.read_text(encoding="utf-8"),rel)
    old=base[rel]
    for r,c in cur.items():
        after_totals[r]+=c
        if r not in old: new.append({"file":rel,"rule":r,"old":0,"new":c})
        elif c>old[r]: higher.append({"file":rel,"rule":r,"old":old[r],"new":c})
    for r,c in old.items():
        before_totals[r]+=c
        if r not in cur: after_totals[r]+=0
refused=bool(higher or new)
lowered=0
if not refused:
    for rel in base:
        p=TARGET/rel
        if not p.exists(): continue
        cur=scan_text(p.read_text(encoding="utf-8"),rel)
        keys=set(base[rel])|set(cur)
        merged={}
        for r in sorted(keys):
            o=base[rel].get(r,0); c=cur.get(r,0)
            v=min(o,c)
            if v>0: merged[r]=v
            if c<o: lowered+=1
        base[rel]=merged
    BASE.write_text(json.dumps({"ticket":"T-EMBER-0011","branch":run["branch"],"head":run["head"],"gate_digest":run["gate_digest"],"files":base},indent=1,sort_keys=True)+chr(10),encoding="utf-8")
out={"ratchet_refused":refused,"higher":higher[:20],"new_entries":new[:20],"higher_count":len(higher),"new_count":len(new),"files_scanned":scanned,"lowered_entries":lowered,"sentence_budget_before":before_totals.get("sentence-budget",0),"sentence_budget_after":after_totals.get("sentence-budget",0),"paragraph_before":before_totals.get("paragraph-budget",0),"paragraph_after":after_totals.get("paragraph-budget",0),"baseline_file":str(BASE),"baseline_bytes":BASE.stat().st_size if BASE.exists() else 0}
print(json.dumps(out,indent=1))
if refused: raise SystemExit(1)
