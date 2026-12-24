import collections, importlib.util, pathlib, re
HERE=pathlib.Path(__file__).resolve().parent
WT=HERE.parents[1]
GATE=pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec=importlib.util.spec_from_file_location("g",GATE); gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
COND=re.compile(r"\b(?:only if|unless|before)\b",re.I)
LIST=re.compile(r"^(\s*(?:[-*+]|\d+[.)])\s+)(.*)$")
SPLIT=re.compile(r"([.!?;](?:[*_)\]}]+)?)\s+")
STRUCT=re.compile(r"^(?:#{1,6}\s|>|\||[-*+]\s|\d+[.)]\s|```)")
TRANS=re.compile(r"^(However|But|Also|Then|Next|Finally|Meanwhile|Instead|Still|Yet|So|For example|In|On|After|Before|When|If|This|That|These|Those|It|They|We|You|The|A|An)\b",re.I)
STOP=set("the and for that with this from into over under after before when where which who what how why all not now one two three four five six seven eight nine ten new old same some each every many most more less just only also very much such other another first second third last next both either neither yes no it he she we you i a an in on at to of by as if or nor".split())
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
def other_delta(old,cur):
    return {r:[int(old.get(r,0)),int(cur.get(r,0))] for r in sorted(set(old)|set(cur)) if r not in ("sentence-budget","paragraph-budget") and int(old.get(r,0))!=int(cur.get(r,0))}
def sentences(joined):
    parts=[]; start=0
    for m in SPLIT.finditer(joined):
        piece=joined[start:m.end(1)].strip()
        if piece: parts.append(piece)
        start=m.end()
    tail=joined[start:].strip()
    if tail: parts.append(tail)
    return parts
def content(s):
    return {w for w in re.findall(r"[a-z0-9]+",s.lower()) if len(w)>3 and w not in STOP}
def break_score(parts,i):
    l=content(parts[i-1]); r=content(parts[i]); union=len(l|r) or 1
    score=1.0-(len(l&r)/union)
    if TRANS.search(parts[i]): score+=0.35
    return score
def block_counter(text):
    after=gm.rewrite(text)["after"]
    paras=gm.markdown_lines(FP(after,"b.md"))
    c=collections.Counter()
    for num,joined,iscopy in paras:
        for number,code,detail in gm.check_text(num,joined,iscopy):
            if not code.startswith("sentence-budget") and not code.startswith("paragraph-budget"): c[code]+=1
    return c
def chunk_counter(text,mode,first):
    if mode=="plain": return block_counter(text)
    if mode=="all-item": return block_counter("- "+text)
    return block_counter(("1. " if first else "")+text)
def check_findings(text,item=False):
    return block_counter(text)
def num_spans(joined,parts):
    rx=getattr(gm,"NUMBER",re.compile(r"\b\d+(?:[.,:/-]\d+)*\b"))
    offs=[]; pos=0
    for p in parts: offs.append(pos); pos+=len(p)+1
    text=" ".join(parts); bad=set()
    for m in rx.finditer(text):
        tok=m.group(0)
        if len(tok.replace(",",""))<3: continue
        occ=[i for i,o in enumerate(offs) if o<=m.start()<=o+len(parts[i])]
        if len(occ)==1 and text.count(tok)==1: continue
        idxs=[]
        for m2 in rx.finditer(text):
            if m2.group(0)==tok:
                for i,o in enumerate(offs):
                    if o<=m2.start()<=o+len(parts[i]): idxs.append(i)
        if idxs and min(idxs)<max(idxs):
            for i in range(min(idxs)+1,max(idxs)+1): bad.add(i)
    return bad
def partition(parts,baseline_text,mode="plain",base=None):
    n=len(parts)
    if base is None: base=chunk_counter(baseline_text,mode,True)
    if n<=3:
        return [" ".join(parts)] if base==chunk_counter(" ".join(parts),mode,True) else None
    old_counts=base
    allowed=[False]*n
    nums=num_spans(" ".join(parts),parts)
    for i in range(1,n): allowed[i]=i not in nums and not COND.search(parts[i-1]) and not COND.search(parts[i]) and not STRUCT.match(parts[i].strip())
    best=[None]
    def rec(pos,acc,chunks,score):
        if pos==n:
            if acc==old_counts and (best[0] is None or score>best[0][0]): best[0]=(score,list(chunks))
            return
        for end in range(pos+1,min(n,pos+3)+1):
            if end<n and not allowed[end]: continue
            ch=" ".join(parts[pos:end]); c=chunk_counter(ch,mode,len(chunks)==0); newacc=acc.copy(); ok=True
            for k,v in c.items():
                newacc[k]=newacc.get(k,0)+v
                if newacc[k]>old_counts.get(k,0): ok=False; break
            if not ok: continue
            chunks.append(ch); sc=score+(break_score(parts,pos) if pos>0 else 0)
            rec(end,newacc,chunks,sc); chunks.pop()
    rec(0,collections.Counter(),[],0.0)
    return best[0][1] if best[0] else None
