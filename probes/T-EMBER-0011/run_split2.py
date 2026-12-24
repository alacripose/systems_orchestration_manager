import collections, importlib.util, json, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import split_lib as sl
OFF=pathlib.Path("/mnt/f/Documents/systems_orchestration_manager")
WT=OFF/"lives/ember/lifestream-restore"; TARGET=OFF/"lives/ember/t-ember-0011"
BASE=TARGET/"probes/T-EMBER-0011/baseline.json"
GATE=pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec=importlib.util.spec_from_file_location("g",GATE); gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
class FP:
    def __init__(self,t,rel):
        self.t=t; pp=pathlib.PurePosixPath(rel); self.suffix=pp.suffix or ".md"; self.name=pp.name; self.stem=pp.stem; self.parts=pp.parts
    def read_text(self,encoding=None,errors=None): return self.t
def norm(code):
    if code.startswith("sentence-budget"): return "sentence-budget"
    if code.startswith("paragraph-budget"): return "paragraph-budget"
    if code.startswith("word:"): return "word-choice"
    return code
def scan_text(t,rel):
    after=gm.rewrite(t)["after"]; found,counted,read=gm.scan_file(FP(after,rel)); c=collections.Counter()
    for number,code,detail in found: c[norm(code)]+=1
    return c
tests=sl.selftest()
if not tests["ok"]: print(json.dumps({"tests":tests})); raise SystemExit(1)
base=json.loads(BASE.read_text(encoding="utf-8"))["files"]
changed=[]; rejected=[]; total_splits=0; before_sb=0; after_sb=0; lost=[]; new=[]
files=sorted({o["file"] for o in json.loads((WT/"probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-3ca898b6f07d.json").read_text(encoding="utf-8"))["occurrences"]["sentence-budget"]})
for rel in files:
    p=TARGET/rel
    if not p.exists() or rel not in base: continue
    raw=p.read_text(encoding="utf-8"); fixed,splits,passes=sl.repair_text(raw)
    if fixed==raw: continue
    bm=sl.marker_counts(raw); am=sl.marker_counts(fixed); ch=sl.marker_changes(bm,am)
    for kind,key,b,a in ch:
        if kind=="LOST": lost.append({"file":rel,"marker":key,"before":b,"after":a}); print("LOST",rel,key,b,a)
        else: new.append({"file":rel,"marker":key,"before":b,"after":a}); print("NEW",rel,key,b,a)
    if ch: rejected.append({"file":rel,"reason":"marker"}); continue
    old=base[rel]; cur=scan_text(fixed,rel)
    deltas={r:[old.get(r,0),cur.get(r,0)] for r in sorted(set(old)|set(cur)) if old.get(r,0)!=cur.get(r,0)}
    bad={r:v for r,v in deltas.items() if r not in ("sentence-budget","paragraph-budget")}
    guard_ok, guard_reason = sl.split_guard({k:int(v) for k,v in old.items()}, {k:int(v) for k,v in cur.items()})
    if bad or not guard_ok or cur.get("sentence-budget",0)>=old.get("sentence-budget",0):
        rejected.append({"file":rel,"splits":splits,"deltas":deltas,"guard":guard_reason}); continue
    p.write_text(fixed,encoding="utf-8"); changed.append(rel); total_splits+=splits
    before_sb+=old.get("sentence-budget",0); after_sb+=cur.get("sentence-budget",0)
out={"ticket":"T-EMBER-0011","tests":tests,"files_changed":len(changed),"files_rejected":len(rejected),"splits":total_splits,"sentence_budget_before_changed_files":before_sb,"sentence_budget_after_changed_files":after_sb,"drop":before_sb-after_sb,"lost":len(lost),"new":len(new),"rejected_sample":rejected[:12]}
print(json.dumps(out,indent=1))
if lost or new: raise SystemExit(2)