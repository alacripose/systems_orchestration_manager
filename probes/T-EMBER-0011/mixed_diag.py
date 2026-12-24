import collections, json, pathlib, sys, difflib
HERE=pathlib.Path(__file__).resolve().parent
WT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import split_lib as sl, mixed_lib as ml, mixed_repair as mr
def findings(t,rel):
    after=ml.gm.rewrite(t)["after"]; found,counted,read=ml.gm.scan_file(ml.FP(after,rel)); return found
files=[
 "docs/2026-12-01-ticket-matchmaking-into-the-landing-page.md",
 "projects/basement-chat/logs/2026-12-08-code-mode-and-r11.md",
 "projects/basement-chat/logs/2026-12-08-desktop-bridge-persistence.md",
 "projects/swf-cell-runtime/reports/sentinel-read-as-measurement.md",
 "logs/investigations/2026-12-08-civilians/verdicts-memory-and-identity.md",
 "orchestration-devkit/evidence/buttons-refused-simulate-click-crashes.md",
 "probes/T-MIRA-0003/wasm-drift-record.md",
 "projects/family_radio/docs/BUFFY-MESSAGE-DRAFT.md",
 "projects/swf-cell-runtime/reports/btd5-is-not-a-swf.md"
]
for rel in files:
    p=WT/rel; raw=p.read_text(encoding="utf-8"); mixed,ch=mr.process_markdown(raw)
    print("===",rel,"changed",ch,"raw_lines",len(raw.splitlines()),"mixed_lines",len(mixed.splitlines()))
    old=findings(raw,rel); new=findings(mixed,rel)
    oc=collections.Counter(ml.norm(c) for n,c,d in old); nc=collections.Counter(ml.norm(c) for n,c,d in new)
    for r in sorted(set(oc)|set(nc)):
        if r in ("sentence-budget","paragraph-budget") or oc.get(r,0)!=nc.get(r,0):
            print(" rule",r,"old",oc.get(r,0),"new",nc.get(r,0))
            if r in ("paragraph-budget","read-aloud: symbol","read-aloud: unbalanced"):
                od=[(n,d) for n,c,d in old if ml.norm(c)==r]; nd=[(n,d) for n,c,d in new if ml.norm(c)==r]
                print("  old",od[:5]); print("  new",nd[:5])
    sm=difflib.SequenceMatcher(None,raw.splitlines(),mixed.splitlines())
    diffs=[(tag,raw.splitlines()[i1:i2],mixed.splitlines()[j1:j2]) for tag,i1,i2,j1,j2 in sm.get_opcodes() if tag!="equal"]
    print(" diffs",len(diffs))
    for tag,a,b in diffs[:2]:
        print("  ",tag,"old",[x[:100] for x in a[:3]],"new",[x[:100] for x in b[:3]])
