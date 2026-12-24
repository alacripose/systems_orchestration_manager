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
def split_paragraphs(text):
    lines=text.splitlines(); out=[]; block=[]; fence=False; special=False
    def flush():
        nonlocal block,special
        if not block: return
        if special:
            out.extend(block); block=[]; special=False; return
        joined=" ".join(x.strip() for x in block)
        parts=[p for p in gm.SENTENCE_SPLIT.split(joined) if p.strip()]
        if len(parts)<=gm.MAX_PARAGRAPH_SENTENCES:
            out.extend(block)
        else:
            chunks=[" ".join(parts[i:i+gm.MAX_PARAGRAPH_SENTENCES]) for i in range(0,len(parts),gm.MAX_PARAGRAPH_SENTENCES)]
            out.append("\n\n".join(chunks))
        block=[]; special=False
    for raw in lines:
        s=raw.strip()
        if s.startswith("```"):
            flush(); fence=not fence; out.append(raw); continue
        if fence:
            out.append(raw); continue
        if not s:
            flush(); out.append(raw); continue
        if s.startswith(("#","|",">")) or re.match(r"^(?:[-*+]|\d+[.)])\s+",s):
            flush(); out.append(raw); continue
        if not block: special=False
        block.append(raw)
    flush()
    return "\n".join(out)
base=json.loads((HERE/"baseline.json").read_text(encoding="utf-8"))["files"]
files=sorted({o["file"] for o in json.loads((pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-3ca898b6f07d.json")).read_text(encoding="utf-8"))["occurrences"]["sentence-budget"]})
old_sb=old_pb=cur_sb=cur_pb=par_sb=par_pb=both_sb=both_pb=0
guard_files=0; par_ok=0; both_ok=0; par_changed=0; both_changed=0
par_other=collections.Counter(); both_other=collections.Counter(); samples=[]
for rel in files:
    p=WT/rel
    if not p.exists() or rel not in base: continue
    old=base[rel]; raw=p.read_text(encoding="utf-8"); fixed,sp,ps=sl.repair_text(raw)
    if fixed==raw: continue
    cur=scan_text(fixed,rel); ok,reason=sl.split_guard({k:int(v) for k,v in old.items()},{k:int(v) for k,v in cur.items()})
    if ok or "paragraph-budget" not in reason: continue
    guard_files+=1
    old_sb+=old.get("sentence-budget",0); old_pb+=old.get("paragraph-budget",0); cur_sb+=cur.get("sentence-budget",0); cur_pb+=cur.get("paragraph-budget",0)
    pt=split_paragraphs(raw); pc=scan_text(pt,rel)
    par_sb+=pc.get("sentence-budget",0); par_pb+=pc.get("paragraph-budget",0)
    if pt!=raw: par_changed+=1
    pbad={r:[old.get(r,0),pc.get(r,0)] for r in sorted(set(old)|set(pc)) if r!="sentence-budget" and r!="paragraph-budget" and old.get(r,0)!=pc.get(r,0)}
    pok,preason=sl.split_guard({k:int(v) for k,v in old.items()},{k:int(v) for k,v in pc.items()})
    if pok and not pbad: par_ok+=1
    for r in pbad: par_other[r]+=1
    bt=split_paragraphs(fixed); bc=scan_text(bt,rel)
    both_sb+=bc.get("sentence-budget",0); both_pb+=bc.get("paragraph-budget",0)
    if bt!=raw: both_changed+=1
    bbd={r:[old.get(r,0),bc.get(r,0)] for r in sorted(set(old)|set(bc)) if r!="sentence-budget" and r!="paragraph-budget" and old.get(r,0)!=bc.get(r,0)}
    bok,breason=sl.split_guard({k:int(v) for k,v in old.items()},{k:int(v) for k,v in bc.items()})
    if bok and not bbd: both_ok+=1
    for r in bbd: both_other[r]+=1
    if len(samples)<5: samples.append({"file":rel,"old_sb":old.get("sentence-budget",0),"old_pb":old.get("paragraph-budget",0),"cur_sb":cur.get("sentence-budget",0),"cur_pb":cur.get("paragraph-budget",0),"par_sb":pc.get("sentence-budget",0),"par_pb":pc.get("paragraph-budget",0),"both_sb":bc.get("sentence-budget",0),"both_pb":bc.get("paragraph-budget",0),"both_ok":bok,"both_bad":bbd})
out={"guard_files":guard_files,"old_sb":old_sb,"old_pb":old_pb,"cur_sb":cur_sb,"cur_pb":cur_pb,"par_sb":par_sb,"par_pb":par_pb,"par_changed":par_changed,"par_ok":par_ok,"both_sb":both_sb,"both_pb":both_pb,"both_changed":both_changed,"both_ok":both_ok,"par_other":dict(par_other),"both_other":dict(both_other),"samples":samples}
print(json.dumps(out,indent=1))
