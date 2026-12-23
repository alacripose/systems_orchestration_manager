import os, sys, json
keys = [k for k in os.environ if any(s in k.upper() for s in ("RECEIPT", "CLAIM", "PROOF", "DEVKIT", "TICKET", "AGENTS", "SCRIPT"))]
print(json.dumps({"argv": sys.argv, "cwd": os.getcwd(), "env": {k: os.environ[k] for k in keys}}, indent=2))
