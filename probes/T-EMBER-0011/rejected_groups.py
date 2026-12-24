import collections, importlib.util, json, pathlib, sys
HERE=pathlib.Path(__file__).resolve().parent
WT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import split_lib as sl
OFF=pathlib.Path("/mnt/f/Documents/systems_orchestration_manager")
RUN=OFF/"lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-3ca898b6f07d.json"
BASE=HERE/"baseline.json"
GATE=OFF.parent/"prose-fundamentals/tools/family_prose_gate.py"
if not GATE.exists(): GATE=pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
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
base=json.loads(BASE.read_text(encoding="utf-8"))["files"]
files=sorted({o["file"] for o in json.loads(RUN.read_text(encoding="utf-8"))["occurrences"]["sentence-budget"]})
rejected=[]; group=collections.Counter(); rule_group=collections.Counter(); examples=collections.defaultdict(list); changed=0; nochange=0
for rel in files:
    p=WT/rel
    if not p.exists() or rel not in base:
        continue
    old=base[rel]; raw=p.read_text(encoding="utf-8"); fixed,splits,passes=sl.repair_text(raw)
    if fixed==raw:
        nochange+=1; continue
    ch=sl.marker_changes(sl.marker_counts(raw),sl.marker_counts(fixed))
    cur=scan_text(fixed,rel)
    delta={r:[old.get(r,0),cur.get(r,0)] for r in sorted(set(old)|set(cur)) if old.get(r,0)!=cur.get(r,0)}
    ok,reason=sl.split_guard({k:int(v) for k,v in old.items()},{k:int(v) for k,v in cur.items()})
    other=[r for r in delta if r not in ("sentence-budget","paragraph-budget")]
    reasons=[]
    if ch: reasons.append("marker")
    if not ok: reasons.append("guard:"+reason.split(" ")[0])
    for r in other: reasons.append("rule:"+r)
    if cur.get("sentence-budget",0)>=old.get("sentence-budget",0): reasons.append("no-lowering")
    if not reasons:
        changed+=1; continue
    primary=reasons[0]
    rejected.append({"file":rel,"reasons":reasons,"splits":splits,"delta":delta,"guard":reason})
    for r in reasons: group[r]+=1
    rule_group[primary]+=1
    if len(examples[primary])<5: examples[primary].append(rel)
for r,n in group.most_common(): print("GROUP",r,n)
print("SUMMARY",json.dumps({"total_files":len(files),"rejected":len(rejected),"changed_now":changed,"nochange":nochange,"by_reason":dict(group.most_common()),"by_primary":dict(rule_group.most_common()),"examples":dict(examples)},indent=1))
