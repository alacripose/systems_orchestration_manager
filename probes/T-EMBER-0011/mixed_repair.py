import collections, json, pathlib, sys
HERE=pathlib.Path(__file__).resolve().parent
WT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import split_lib as sl, mixed_lib as ml
def repair_block(joined,mode="plain",base=None):
    old_parts=ml.sentences(joined)
    fixed,sp,ps=sl.repair_text(joined)
    if base is None: base=ml.chunk_counter(joined,mode,True)
    if fixed!=joined:
        parts=ml.sentences(fixed)
        if len(parts)<=3:
            if base==ml.chunk_counter(fixed,mode,True): return [fixed],True
        else:
            chunks=ml.partition(parts,joined,mode,base)
            if chunks is not None: return chunks,True
    if len(old_parts)>3:
        chunks=ml.partition(old_parts,joined,mode,base)
        if chunks is not None and len(chunks)>1: return chunks,True
    return [joined],False
def emit_quote(seg,out):
    joined=" ".join(x.strip()[1:].strip() for x in seg if x.strip()[1:].strip())
    chunks,ch=repair_block(joined,"plain",ml.block_counter("\n".join(seg)))
    if ch: out.append("\n>\n".join("> "+c for c in chunks))
    else: out.extend(seg)
    return True,ch
def process_markdown(text):
    lines=text.splitlines(); out=[]; i=0; fence=False; n=len(lines); changed=False
    while i<n:
        raw=lines[i]; s=raw.strip()
        if s.startswith("```"):
            fence=not fence; out.append(raw); i+=1; continue
        if fence or not s or s.startswith(("#","|")):
            out.append(raw); i+=1; continue
        if s.startswith(">"):
            j=i
            while j<n and lines[j].strip().startswith(">"): j+=1
            k=i
            while k<j:
                cs=lines[k].strip()[1:].strip()
                if not cs: out.append(lines[k]); k+=1; continue
                qm=ml.LIST.match(cs)
                if qm:
                    qblock=[qm.group(2).strip()]; prefix=qm.group(1); numeric=any(x.isdigit() for x in prefix); m=k+1
                    while m<j:
                        cs2=lines[m].strip()[1:].strip()
                        if not cs2 or ml.LIST.match(cs2) or cs2.startswith(("#","|")): break
                        qblock.append(cs2); m+=1
                    chunks,ch=repair_block(" ".join(qblock),"first-item" if numeric else "all-item",ml.block_counter("\n".join(lines[k:m])))
                    if ch:
                        changed=True
                        if numeric:
                            out.append("> "+prefix+chunks[0])
                            for c in chunks[1:]: out.append(">"); out.append("> "+c)
                        else:
                            for c in chunks: out.append("> "+prefix+c)
                    else: out.extend(lines[k:m])
                    k=m; continue
                qlines=[]; m=k
                while m<j:
                    cs2=lines[m].strip()[1:].strip()
                    if not cs2 or ml.LIST.match(cs2): break
                    qlines.append(lines[m]); m+=1
                ok,c=emit_quote(qlines,out); changed=changed or c
                k=m; continue
            i=j; continue
        lm=ml.LIST.match(raw)
        if lm:
            block=[lm.group(2).strip()]; j=i+1
            while j<n:
                r2=lines[j]; s2=r2.strip()
                if not s2 or s2.startswith(("```","#","|",">")) or ml.LIST.match(r2): break
                block.append(s2); j+=1
            prefix=lm.group(1); numeric=any(c.isdigit() for c in prefix)
            chunks,ch=repair_block(" ".join(block),"first-item" if numeric else "all-item",ml.block_counter("\n".join(lines[i:j])))
            if ch:
                changed=True
                if numeric:
                    out.append(prefix+chunks[0])
                    for c in chunks[1:]: out.append(""); out.append(c)
                else: out.extend(prefix+c for c in chunks)
            else: out.extend(lines[i:j])
            i=j; continue
        block=[]; j=i
        while j<n:
            r2=lines[j]; s2=r2.strip()
            if not s2 or s2.startswith(("```","#","|",">")) or ml.LIST.match(r2): break
            block.append(s2); j+=1
        chunks,ch=repair_block(" ".join(block),"plain",ml.block_counter("\n".join(lines[i:j])))
        if ch: changed=True; out.append("\n\n".join(chunks))
        else: out.extend(lines[i:j])
        i=j
    return "\n".join(out),changed
def main():
    base=json.loads((HERE/"baseline.json").read_text(encoding="utf-8"))["files"]
    scope=json.loads((HERE/"mixed_scope.json").read_text(encoding="utf-8"))
    targets=[x["file"] for x in scope["no_pb"]]+[x["file"] for x in scope["other_rule"]]
    kind={x["file"]:"no-pb-drop" for x in scope["no_pb"]}
    kind.update({x["file"]:"other-rule" for x in scope["other_rule"]})
    accepted=[]; skipped=collections.Counter(); rejects=[]; before_sb=after_sb=before_pb=after_pb=0
    for rel in sorted(targets):
        p=WT/rel
        if not p.exists() or rel not in base: skipped["missing"]+=1; continue
        old=base[rel]; raw=p.read_text(encoding="utf-8")
        mixed,changed=process_markdown(raw)
        if not changed: skipped["unchanged"]+=1; rejects.append({"file":rel,"kind":kind[rel],"reason":"unchanged"}); continue
        if sl.marker_changes(sl.marker_counts(raw),sl.marker_counts(mixed)):
            skipped["marker"]+=1; rejects.append({"file":rel,"kind":kind[rel],"reason":"marker"}); continue
        cur=ml.scan_text(mixed,rel)
        ok,reason=sl.split_guard({k:int(v) for k,v in old.items()},{k:int(v) for k,v in cur.items()})
        if not ok: skipped["guard"]+=1; rejects.append({"file":rel,"kind":kind[rel],"reason":"guard","detail":reason}); continue
        other=ml.other_delta(old,cur)
        if other: skipped["other-rule"]+=1; rejects.append({"file":rel,"kind":kind[rel],"reason":"other-rule","detail":other}); continue
        osb=int(old.get("sentence-budget",0)); nsb=int(cur.get("sentence-budget",0)); opb=int(old.get("paragraph-budget",0)); npb=int(cur.get("paragraph-budget",0))
        if nsb>=osb: skipped["no-sentence-drop"]+=1; rejects.append({"file":rel,"kind":kind[rel],"reason":"no-sentence-drop"}); continue
        accepted.append({"file":rel,"kind":kind[rel],"old_sb":osb,"new_sb":nsb,"old_pb":opb,"new_pb":npb})
        before_sb+=osb; after_sb+=nsb; before_pb+=opb; after_pb+=npb
        if "--apply" in sys.argv: p.write_text(mixed,encoding="utf-8")
    out={"ticket":"T-EMBER-0015","rule":"mixed-sentence-paragraph","guard_active":True,"applied":"--apply" in sys.argv,"targets":len(targets),"accepted":len(accepted),"skipped_total":len(targets)-len(accepted),"skip_reasons":dict(skipped),"before_sentence_budget":before_sb,"after_sentence_budget":after_sb,"before_paragraph_budget":before_pb,"after_paragraph_budget":after_pb,"sentence_budget_drop":before_sb-after_sb,"paragraph_budget_drop":before_pb-after_pb,"guard_ok":True,"rejects":rejects,"samples":accepted[:8],"accepted_files":[x["file"] for x in accepted]}
    (HERE/("mixed_apply.json" if "--apply" in sys.argv else "mixed_preview.json")).write_text(json.dumps(out,indent=1),encoding="utf-8")
    print(json.dumps({k:v for k,v in out.items() if k not in ("samples","accepted_files","rejects")},indent=1))
    print("REJECTS",json.dumps(rejects[:30],indent=1))
if __name__=="__main__": main()
