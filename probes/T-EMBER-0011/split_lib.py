import re
ABBREV=set("dr mr mrs ms prof sr jr st vs etc e.g i.e u.s u.k a.m p.m fig vol inc ltd co mt jan feb mar apr jun jul aug sep sept oct nov dec".split())
COND=re.compile(r"\b(?:only if|unless|before)\b",re.I)
SEAM=re.compile(r",(\s+)(and|but|so|while)(\s+)",re.I)
COMMON=set("The And But So While This That These Those There Then They Their Them With From Into Over Under After Before Between Because Although Though When Where Which Who Whom What How Why All Not Now One Two Three Four Five Six Seven Eight Nine Ten New Old Same Some Each Every Many Most More Less Just Only Also Very Much Such Other Another First Second Third Last Next Both Each Either Neither Yes No It He She We You I A An In On At To Of For By As If Or Nor Do Does Did Can Will Would Should Could May Might Must Have Has Had Were Was Are Is Be Been Being Not Sentence Two Three".split())
NUM=re.compile(r"\b\d+(?:[.,:/-]\d+)*\b")
NAME=re.compile(r"\b[A-Z][a-z]{2,}\b")
PATH=re.compile(r"(?:[A-Za-z]:)?(?:[A-Za-z0-9_.-]+[\\/])+(?:[A-Za-z0-9_-](?:[A-Za-z0-9_.-]*[A-Za-z0-9_-])?)")
B3=re.compile(r"blake3:[0-9a-f]+")
TID=re.compile(r"T-EMBER-\d+")

def protected_mask(text):
    m=[False]*len(text)
    for rx in (re.compile(r"`[^`]*`"),re.compile(r"\]\([^)]+\)")):
        for x in rx.finditer(text):
            for k in range(x.start(),x.end()): m[k]=True
    return m

def clean_words(s):
    t=re.sub(r"\[([^\]]+)\]\([^)]+\)",r"\1",s)
    t=t.replace("**","").replace("__","")
    t=re.sub(r"`[^`]*`","code",t)
    t=t.replace(chr(8212),", ").replace(chr(8211),", ").replace(";",".")
    return t.split()

def split_sentences(text):
    mask=protected_mask(text); parts=[]; start=0; i=0; n=len(text)
    while i<n:
        ch=text[i]
        if ch in ".!?" and not mask[i]:
            if ch==".":
                if i>0 and i+1<n and text[i-1].isdigit() and text[i+1].isdigit():
                    i+=1; continue
                if i+2<n and text[i+1].isalpha() and text[i+2]==".":
                    i+=1; continue
                mm=re.search(r"([A-Za-z][A-Za-z.]*)$",text[start:i])
                w=mm.group(1) if mm else ""
                wl=w.lower().rstrip(".")
                if wl in ABBREV or (len(wl)==1 and wl.isalpha() and w.upper()==w):
                    i+=1; continue
            j=i+1
            close=chr(34)+chr(39)+")]}"
            while j<n and text[j] in close: j+=1
            if j==n or text[j].isspace():
                while j<n and text[j].isspace(): j+=1
                parts.append(text[start:j]); start=j; i=j; continue
        if ch==";" and not mask[i]:
            j=i+1
            if j<n and text[j].isspace():
                while j<n and text[j].isspace(): j+=1
                parts.append(text[start:j]); start=j; i=j; continue
        i+=1
    if start<n: parts.append(text[start:])
    if not parts and text: parts=[text]
    return parts

def marker_counts(text):
    out={}
    for cat,rx in (("number",NUM),("name",NAME),("path",PATH),("blake3",B3),("tid",TID)):
        for mm in rx.finditer(text):
            tok=mm.group(0)
            if cat=="name" and tok in COMMON: continue
            k=cat+":"+tok; out[k]=out.get(k,0)+1
    return out

def marker_changes(before,after):
    out=[]
    for k in sorted(set(before)|set(after)):
        b=before.get(k,0); a=after.get(k,0)
        if a<b: out.append(("LOST",k,b,a))
        elif a>b: out.append(("NEW",k,b,a))
    return out

def repair_pass(text):
    mask=protected_mask(text); masked="".join("X" if b else c for c,b in zip(text,mask)); pieces=split_sentences(text); spans=[]; off=0
    for p in pieces:
        spans.append((off,off+len(p))); off+=len(p)
    new=text; applied=0
    for s,e in reversed(spans):
        body=text[s:e]; mb=masked[s:e]; stripped=body.strip()
        if not stripped or COND.search(stripped): continue
        if len(clean_words(stripped))<=18: continue
        cands=[]
        for mm in SEAM.finditer(mb):
            if mb[mm.start()]!=",": continue
            left=body[:mm.start()]; right=body[mm.start(2):]
            lw=len(clean_words(left)); rw=len(clean_words(right))
            if lw<8 or rw<8: continue
            al=(1 if lw>18 else 0)+(1 if rw>18 else 0)
            if al>1: continue
            cands.append((al,max(lw,rw),abs(lw-rw),mm.start(),mm,lw,rw))
        if not cands: continue
        cands.sort(); al,mx,df,st,mm,lw,rw=cands[0]
        comma=mm.start(); cs=mm.start(2); ce=mm.end(2); conj=body[cs:ce]
        rep=body[:comma]+"."+body[comma+1:cs]+conj[0].upper()+conj[1:]+body[ce:]
        new=new[:s]+rep+new[e:]; applied+=1
    return new,applied

def repair_text(text,max_passes=12):
    total=0; passes=0
    for _ in range(max_passes):
        new,n=repair_pass(text)
        if not n: break
        passes+=1; total+=n; text=new
    return text,total,passes

def split_guard(old_counts, new_counts):
    """Allow a sentence-budget drop only when paragraph-budget stays level or lower."""
    old_s = int(old_counts.get("sentence-budget", 0))
    new_s = int(new_counts.get("sentence-budget", 0))
    old_p = int(old_counts.get("paragraph-budget", 0))
    new_p = int(new_counts.get("paragraph-budget", 0))
    if new_s < old_s and new_p > old_p:
        return False, f"paragraph-budget raised old={old_p} new={new_p} while sentence-budget lowered old={old_s} new={new_s}"
    if new_s > old_s:
        return False, f"sentence-budget raised old={old_s} new={new_s}"
    if new_p > old_p:
        return False, f"paragraph-budget raised old={old_p} new={new_p}"
    return True, ""

def selftest():
    details=[]; ok=True
    cases=[("Dr. Smith stayed. He left.",2),("Use e.g. this item. J. Smith wrote the U.S. report.",2),("He said "+chr(34)+"stop."+chr(34)+" Then left.",2),("We ship v1.2.3 today. It works.",2),("First sentence. tail without stop",2),("One. Two; three",3)]
    for text,want in cases:
        parts=split_sentences(text)
        if len(parts)!=want or "".join(parts)!=text:
            ok=False; details.append({"case":text,"parts":parts})
    src="Alpha one two three four five six seven eight nine, and ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen."
    fixed,splits,passes=repair_text(src)
    wl=lambda s: re.findall(r"[A-Za-z0-9]+",s.lower())
    if splits<1 or wl(src)!=wl(fixed) or marker_changes(marker_counts(src),marker_counts(fixed)):
        ok=False; details.append({"repair":fixed,"splits":splits})
    loss=marker_changes(marker_counts("T-EMBER-0011 has blake3:abc123 and 42 Ember."),marker_counts("has blake3:abc123 and 42 Ember."))
    if not any(x[0]=="LOST" for x in loss): ok=False; details.append({"loss":loss})
    cond="Alpha one two three four five six seven eight nine, and ten eleven twelve thirteen fourteen fifteen sixteen only if this condition stays whole."
    cf,cs,_=repair_text(cond)
    if cs!=0: ok=False; details.append({"cond":cf,"splits":cs})
    allowed, why = split_guard({"sentence-budget": 5, "paragraph-budget": 2}, {"sentence-budget": 4, "paragraph-budget": 2})
    if not allowed:
        ok=False; details.append({"guard_allow":why})
    allowed, why = split_guard({"sentence-budget": 5, "paragraph-budget": 2}, {"sentence-budget": 4, "paragraph-budget": 3})
    if allowed or "paragraph-budget" not in why:
        ok=False; details.append({"guard_refuse":why})
    return {"ok":ok,"details":details}