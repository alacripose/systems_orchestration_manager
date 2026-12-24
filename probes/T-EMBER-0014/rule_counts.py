import collections, importlib.util, json, pathlib, subprocess, sys
GD="/mnt/f/Documents/systems_orchestration_manager/.git"
GATE="/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py"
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
def kind_of(pth): return "AGENTS" if pathlib.PurePosixPath(pth).name == "AGENTS.md" else "MD"
def walk_order(entries, prune):
    tree={}; children={}
    for p,oid in entries:
        parts=p.split("/"); d="/".join(parts[:-1]); tree.setdefault(d,[]).append((parts[-1],p,oid))
        for i in range(len(parts)-1):
            par="/".join(parts[:i]); children.setdefault(par,set()).add(parts[i])
    def rec(d):
        out=[(p,oid) for _,p,oid in sorted(tree.get(d,[]), key=lambda x:x[0].upper())]
        for sub in sorted(children.get(d,set()), key=str.upper):
            if sub.lower() in prune: continue
            cd=(d+"/"+sub) if d else sub; out.extend(rec(cd))
        return out
    return rec("")
def scan_ref(ref):
    r=subprocess.run(["git","--git-dir="+GD,"ls-tree","-r","-z",ref],capture_output=True,timeout=60)
    if r.returncode: raise RuntimeError(str(r.stderr[:300]))
    entries=[]
    for item in r.stdout.split(b"\0"):
        if not item: continue
        meta,path=item.split(b"\t",1); parts=meta.decode().split()
        if len(parts)>=3 and parts[1]=="blob" and path.lower().endswith(b".md"): entries.append((path.decode(),parts[2]))
    ordered=walk_order(entries, gm.PRUNE)
    keys=list(dict.fromkeys((oid,kind_of(pth)) for pth,oid in ordered))
    uniq=list(dict.fromkeys(oid for oid,kind in keys))
    p=subprocess.run(["git","--git-dir="+GD,"cat-file","--batch"],input=("\n".join(uniq)+"\n").encode(),capture_output=True,timeout=120)
    if p.returncode: raise RuntimeError(str(p.stderr[:300]))
    out=p.stdout; pos=0; blobs={}
    for oid in uniq:
        nl=out.find(b"\n",pos); header=out[pos:nl].decode().split(); size=int(header[2]); pos=nl+1; data=out[pos:pos+size]; pos+=size+1; blobs[oid]=data
    scan={}
    for oid,kind in keys:
        t=blobs[oid].decode("utf-8","replace"); after=gm.rewrite(t)["after"]
        rel=(oid+"/AGENTS.md") if kind=="AGENTS" else (oid+".md")
        seenr,counted,read=gm.scan_file(FP(after,rel)); c=collections.Counter(norm(code) for n,code,d in seenr)
        scan[(oid,kind)]=(c,read,len(after.encode("utf-8")))
    total=collections.Counter(); prose=0; files=0; skipped=0; capped=False
    for pth,oid in ordered:
        if files>=gm.MAX_FILES_PER_PROJECT: capped=True; break
        c,read,size=scan[(oid,kind_of(pth))]
        if size>gm.MAX_FILE_BYTES: skipped+=1; continue
        files+=1; total.update(c); prose+=read
    return {"ref":ref,"files_walked":files,"prose_strings":prose,"findings":sum(total.values()),"sentence-budget":total.get("sentence-budget",0),"paragraph-budget":total.get("paragraph-budget",0),"capped":capped,"skipped_large":skipped,"rules":dict(sorted(total.items()))}
if __name__=="__main__":
    print(json.dumps(scan_ref(sys.argv[1]),indent=1))
