import json
import os
import platform
import subprocess

out = {"carrier": "wsl.exe -d Debian -e python3"}
try:
    with open("/etc/os-release", "r", encoding="utf-8") as f:
        out["os_release"] = f.read().strip().splitlines()
except Exception as e:
    out["os_release_error"] = str(e)
out["python"] = platform.python_version()
out["uname"] = " ".join(platform.uname())
for prog in ["/usr/local/bin/node", "/usr/bin/node", "/usr/bin/python3", "/usr/bin/java", "/usr/bin/javac"]:
    out["exists " + prog] = os.path.exists(prog)
if os.path.exists("/usr/local/bin/node"):
    r = subprocess.run(["/usr/local/bin/node", "--version"], capture_output=True, text=True, timeout=30)
    out["node_version"] = (r.stdout + r.stderr).strip()
print(json.dumps(out, indent=1))
