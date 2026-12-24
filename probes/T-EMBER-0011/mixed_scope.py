import collections, importlib.util, json, pathlib, re, sys
HERE=pathlib.Path(__file__).resolve().parent
WT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import split_lib as sl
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
def chunks_of(joined):
    parts=[p for p in re.split(r"(?<=[.!?;])\s+",joined) if p.strip()]
    if len(parts)<=gm.MAX_PARAGRAPH_SENTENCES: return None
    return [" ".join(parts[i:i+gm.MAX_PARAGRAPH_SENTENCES]) for i in range(0,len(parts),gm.MAX_PARAGRAPH_SENTENCES)]
LIST=re.compile(r"^(\s*(?:[-*+]|\d+[.)])\s+)(.*)$")
def split_paragraphs(text):
    lines=text.splitlines(); out=[]; i=0; fence=False; n=len(lines)
    while i<n:
        raw=lines[i]; s=raw.strip()
        if s.startswith("```"):
            fence=not fence; out.append(raw); i+=1; continue
        if fence or not s:
            out.append(raw); i+=1; continue
        if s.startswith(("#","|")):
            out.append(raw); i+=1; continue
        lm=LIST.match(raw)
        if lm:
            cs=chunks_of(lm.group(2).strip())
            if cs: out.extend(lm.group(1)+x for x in cs)
            else: out.append(raw)
            i+=1; continue
        if s.startswith(">"):
            block=[]
            while i<n and lines[i].strip().startswith(">"):
                q=lines[i].strip()[1:].strip()
                if q: block.append(q)
                i+=1
            cs=chunks_of(" ".join(block))
            if cs: out.append("\n>\n".join("> "+x for x in cs))
            else: out.extend("> "+x for x in block)
            continue
        block=[]
        while i<n:
            raw2=lines[i]; s2=raw2.strip()
            if not s2 or s2.startswith(("```","#","|",">")) or LIST.match(raw2): break
            block.append(raw2.strip()); i+=1
        cs=chunks_of(" ".join(block))
        if cs: out.append("\n\n".join(cs))
        else: out.extend(block)
    return "\n".join(out)
base=json.loads((HERE/"baseline.json").read_text(encoding="utf-8"))["files"]
run=pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-3ca898b6f07d.json")
files=sorted({o["file"] for o in json.loads(run.read_text(encoding="utf-8"))["occurrences"]["sentence-budget"]})
cats=collections.Counter(); no_pb=[]; other_rule=[]; samples=[]; other_counts=collections.Counter(); old_pb_hist=collections.Counter()
for rel in files:
    p=WT/rel
    if not p.exists() or rel not in base: continue
    old=base[rel]; raw=p.read_text(encoding="utf-8")
    rawc=scan_text(raw,rel)
    if dict(rawc)!= {k:int(v) for k,v in old.items()}:
        cats["already-changed"]+=1; continue
    fixed,sp,ps=sl.repair_text(raw)
    if fixed==raw: cats["no-sentence-change"]+=1; continue
    cur=scan_text(fixed,rel); ok,reason=sl.split_guard({k:int(v) for k,v in old.items()},{k:int(v) for k,v in cur.items()})
    if ok or "paragraph-budget" not in reason: cats["not-guard-pb"]+=1; continue
    pt=split_paragraphs(raw)
    if pt==raw: cats["pt-unchanged"]+=1; continue
    if sl.marker_changes(sl.marker_counts(raw),sl.marker_counts(pt)): cats["marker"]+=1; continue
    pc=scan_text(pt,rel)
    if pc.get("paragraph-budget",0)>=old.get("paragraph-budget",0):
        cats["no-pb-drop"]+=1; no_pb.append({"file":rel,"old_sb":old.get("sentence-budget",0),"old_pb":old.get("paragraph-budget",0),"fixed_sb":cur.get("sentence-budget",0),"fixed_pb":cur.get("paragraph-budget",0),"pt_pb":pc.get("paragraph-budget",0)})
        old_pb_hist[old.get("paragraph-budget",0)]+=1
        continue
    other={r:[old.get(r,0),pc.get(r,0)] for r in sorted(set(old)|set(pc)) if r not in ("sentence-budget","paragraph-budget") and old.get(r,0)!=pc.get(r,0)}
    if other:
        cats["other-rule"]+=1; other_rule.append({"file":rel,"other":other,"old_sb":old.get("sentence-budget",0),"old_pb":old.get("paragraph-budget",0),"fixed_sb":cur.get("sentence-budget",0),"fixed_pb":cur.get("paragraph-budget",0),"pt_pb":pc.get("paragraph-budget",0)})
        for r in other: other_counts[r]+=1
        continue
    cats["accepted-t14-or-clean"]+=1
    if len(samples)<5: samples.append(rel)
out={"ticket":"T-EMBER-0015","cats":dict(cats),"old_pb_hist_no_pb":dict(old_pb_hist),"other_counts":dict(other_counts),"no_pb":no_pb,"other_rule":other_rule,"samples":samples}
(HERE/"mixed_scope.json").write_text(json.dumps(out,indent=1),encoding="utf-8")
print(json.dumps({k:v for k,v in out.items() if k not in ("no_pb","other_rule")},indent=1))
print("NO_PB_HEAD",json.dumps(no_pb[:4],indent=1))
print("OTHER_RULE",json.dumps(other_rule[:20],indent=1))
