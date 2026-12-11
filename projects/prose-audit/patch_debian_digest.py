"""The sha256sum digest is the second token, not the wc line count; read the file as bytes."""
from __future__ import annotations

import pathlib

FIX = pathlib.Path("F:/Documents/systems_orchestration_manager/projects/prose-audit/fix_debian_and_log.py")
text = FIX.read_text(encoding="utf-8")
text = text.replace('host_digest = (head.stdout or "").split()[0] if head.stdout else ""',
                    'host_digest = (head.stdout or "").split()[-2] if head.stdout else ""')
FIX.write_text(text, encoding="utf-8", newline="\n")

SWEEP = pathlib.Path("F:/Documents/prose-fundamentals/tools/sweep.py")
text = SWEEP.read_text(encoding="utf-8")
text = text.replace('host_digest = (head.stdout or "").split()[0] if head.stdout else ""',
                    'host_digest = (head.stdout or "").split()[-2] if head.stdout else ""')
text = text.replace('body = debian_view._ssh(f"cat {remote}")',
                    'body = debian_view._ssh(f"cat {remote}", binary=True)')
text = text.replace('local.write_text(body.stdout, encoding="utf-8", newline="\\n")\n        digest = hashlib.sha256(body.stdout.encode("utf-8")).hexdigest()',
                    'local.write_bytes(body.stdout)\n        digest = hashlib.sha256(body.stdout).hexdigest()')
text = text.replace('"lines": len(body.stdout.splitlines()),\n                    "bytes": len(body.stdout.encode("utf-8"))})',
                    '"lines": body.stdout.decode("utf-8", errors="replace").count("\\n"),\n                    "bytes": len(body.stdout)})')
SWEEP.write_text(text, encoding="utf-8", newline="\n")
print("patched", FIX)
print("patched", SWEEP)
