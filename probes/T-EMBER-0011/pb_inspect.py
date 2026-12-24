import importlib.util, json, pathlib, sys
HERE=pathlib.Path(__file__).resolve().parent
WT=HERE.parents[1]
sys.path.insert(0,str(HERE)); import split_lib as sl
import paragraph_repair as pr
GATE=pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec=importlib.util.spec_from_file_location("g",GATE); gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
base=json.loads((HERE/"baseline.json").read_text(encoding="utf-8"))["files"]
run=pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-3ca898b6f07d.json")
files=sorted({o["file"] for o in json.loads(run.read_text(encoding="utf-8"))["occurrences"]["sentence-budget"]})
shown=0
for rel in files:
    p=WT/rel
    if not p.exists() or rel not in base: continue
    old=base[rel]; raw=p.read_text(encoding="utf-8"); fixed,sp,ps=sl.repair_text(raw)
    if fixed==raw: continue
    cur=pr.scan_text(fixed,rel); ok,reason=sl.split_guard({k:int(v) for k,v in old.items()},{k:int(v) for k,v in cur.items()})
    if ok or "paragraph-budget" not in reason: continue
    pt=pr.split_paragraphs(raw); pc=pr.scan_text(pt,rel)
    if pc.get("paragraph-budget",0)<old.get("paragraph-budget",0): continue
    print("SKIP",rel,"old_pb",old.get("paragraph-budget",0),"new_pb",pc.get("paragraph-budget",0))
    if shown<1 and old.get("paragraph-budget",0)>0:
        shown+=1
        fp=pr.FP(raw,rel)
        for num,txt,is_copy in gm.markdown_lines(fp):
            n=len([x for x in gm.SENTENCE_SPLIT.split(txt) if x.strip()])
            if n>gm.MAX_PARAGRAPH_SENTENCES:
                print("  PBITEM line",num,"sent",n,"preview",repr(txt[:120]))
    if shown>=2: break
