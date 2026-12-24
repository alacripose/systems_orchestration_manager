import os,re
base="/mnt/f/Documents/prose-fundamentals"
for root,dirs,files in os.walk(base):
    dirs[:]=[d for d in dirs if d not in (".git","__pycache__")]
    for f in files:
        if "writ" in f.lower() or "prose" in f.lower() or f.endswith(".py"):
            print(os.path.relpath(os.path.join(root,f),base))
t=open(base+"/tools/sweep.py",encoding="utf-8").read()
print("SWEEP_DEFS",re.findall(r"^def \w+\([^)]*\)",t,re.M)[:40])
print("SWEEP_HEAD",t[:1500])
