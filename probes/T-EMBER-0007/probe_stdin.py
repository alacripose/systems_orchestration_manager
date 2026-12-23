import sys, os, json
data = sys.stdin.read() if not sys.stdin.isatty() else "TTY"
print(json.dumps({"stdin": data, "keys": sorted(os.environ.keys()), "cwd": os.getcwd()}, indent=2))
