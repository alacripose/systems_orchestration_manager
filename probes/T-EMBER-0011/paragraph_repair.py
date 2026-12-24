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
            if cs:
                out.extend(lm.group(1)+x for x in cs)
            else:
                out.append(raw)
            i+=1; continue
        if s.startswith(">"):
            block=[]
            while i<n and lines[i].strip().startswith(">"):
                q=lines[i].strip()[1:].strip()
                if q: block.append(q)
                i+=1
            cs=chunks_of(" ".join(block))
            if cs:
                out.append("\n>\n".join("> "+x for x in cs))
            else:
                out.extend("> "+x for x in block)
            continue
        block=[]
        while i<n:
            raw2=lines[i]; s2=raw2.strip()
            if not s2 or s2.startswith(("```","#","|",">")) or LIST.match(raw2): break
            block.append(raw2.strip()); i+=1
        cs=chunks_of(" ".join(block))
        if cs:
            out.append("\n\n".join(cs))
        else:
            out.extend(block)
    return "\n".join(out)
def apply_repair():
    base=json.loads((HERE/"baseline.json").read_text(encoding="utf-8"))["files"]
    run=pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-3ca898b6f07d.json")
    files=sorted({o["file"] for o in json.loads(run.read_text(encoding="utf-8"))["occurrences"]["sentence-budget"]})
    accepted=[]; skipped=collections.Counter(); rejected=[]
    before_pb=after_pb=before_sb=after_sb=0
    for rel in files:
        p=WT/rel
        if not p.exists() or rel not in base: continue
        old=base[rel]; raw=p.read_text(encoding="utf-8"); fixed,sp,ps=sl.repair_text(raw)
        if fixed==raw: continue
        cur=scan_text(fixed,rel); ok,reason=sl.split_guard({k:int(v) for k,v in old.items()},{k:int(v) for k,v in cur.items()})
        if ok or "paragraph-budget" not in reason: continue
        pt=split_paragraphs(raw)
        if pt==raw: skipped["unchanged"]+=1; continue
        if sl.marker_changes(sl.marker_counts(raw),sl.marker_counts(pt)): skipped["marker"]+=1; continue
        pc=scan_text(pt,rel)
        if pc.get("paragraph-budget",0)>=old.get("paragraph-budget",0): skipped["no-pb-drop"]+=1; continue
        other={r:[old.get(r,0),pc.get(r,0)] for r in sorted(set(old)|set(pc)) if r not in ("sentence-budget","paragraph-budget") and old.get(r,0)!=pc.get(r,0)}
        if other: skipped["other-rule"]+=1; rejected.append({"file":rel,"other":other}); continue
        gok,greason=sl.split_guard({k:int(v) for k,v in old.items()},{k:int(v) for k,v in pc.items()})
        if not gok: skipped["guard"]+=1; rejected.append({"file":rel,"guard":greason}); continue
        accepted.append({"file":rel,"old_sb":old.get("sentence-budget",0),"new_sb":pc.get("sentence-budget",0),"old_pb":old.get("paragraph-budget",0),"new_pb":pc.get("paragraph-budget",0)})
        before_pb+=old.get("paragraph-budget",0); after_pb+=pc.get("paragraph-budget",0)
        before_sb+=old.get("sentence-budget",0); after_sb+=pc.get("sentence-budget",0)
        if "--apply" in sys.argv:
            p.write_text(pt,encoding="utf-8")
    out={"ticket":"T-EMBER-0014","rule":"paragraph-budget","guard_active":True,"applied":"--apply" in sys.argv,"files_accepted":len(accepted),"files_skipped":len(rejected)+sum(v for k,v in skipped.items() if k not in ("unchanged","no-pb-drop")),"skip_reasons":dict(skipped),"before_sentence_budget":before_sb,"after_sentence_budget":after_sb,"before_paragraph_budget":before_pb,"after_paragraph_budget":after_pb,"paragraph_budget_drop":before_pb-after_pb,"guard_ok":True,"samples":accepted[:8],"rejected_sample":rejected[:8]}
    print(json.dumps(out,indent=1))
if __name__=="__main__": apply_repair()
