"""Read the three Debian registers over the family carrier and record them in sweep.json."""
from __future__ import annotations

import pathlib

SWEEP = pathlib.Path("F:/Documents/prose-fundamentals/tools/sweep.py")
text = SWEEP.read_text(encoding="utf-8")
old_start = text.index("def carrier_state()")
old_end = text.index("def main()")
new_func = '''def debian_rows(inventory) -> list[dict]:
    """Read each Debian register over `debian_view._ssh`, then gate the exact bytes."""
    sys.path.insert(0, "F:/Documents/popit-shell")
    try:
        import debian_view
    except Exception as error:  # the carrier is absent; name the failure, never skip it
        return [{"name": item.get("name"), "root": item.get("root"), "state": "refused",
                 "code": "debian-register-unread",
                 "detail": f"debian_view unavailable: {type(error).__name__}: {error}"[:300],
                 "findings": None, "prose_strings": 0}
                for item in inventory.get("debian") or []]
    out, work = [], ROOT / "debian-copy"
    work.mkdir(parents=True, exist_ok=True)
    for item in inventory.get("debian") or []:
        name, root = item.get("name"), item.get("root")
        remote = f"{root}/AGENTS.md"
        head = debian_view._ssh(f"wc -lc {remote}; sha256sum {remote}")
        if head.returncode != 0:
            out.append({"name": name, "root": root, "state": "refused",
                        "code": "debian-register-unread",
                        "detail": (head.stderr or head.stdout or "")[-300:],
                        "findings": None, "prose_strings": 0})
            continue
        host_digest = (head.stdout or "").split()[0] if head.stdout else ""
        body = debian_view._ssh(f"cat {remote}")
        if body.returncode != 0 or not body.stdout:
            out.append({"name": name, "root": root, "state": "refused",
                        "code": "debian-register-unread",
                        "detail": (body.stderr or "empty read")[-300:],
                        "findings": None, "prose_strings": 0})
            continue
        local = work / f"{name}.md"
        local.write_text(body.stdout, encoding="utf-8", newline="\\n")
        digest = hashlib.sha256(body.stdout.encode("utf-8")).hexdigest()
        hits, seen = module.scan([local])
        out.append({"name": name, "root": root, "path": remote,
                    "state": "pass" if not hits else "refused",
                    "code": "" if not hits else "prose-refused",
                    "findings": len(hits), "prose_strings": seen,
                    "sha256": digest, "host_sha256": host_digest,
                    "sha256_matches": digest == host_digest,
                    "lines": len(body.stdout.splitlines()),
                    "bytes": len(body.stdout.encode("utf-8"))})
    shutil.rmtree(work, ignore_errors=True)
    return out


'''
text = text[:old_start] + new_func + text[old_end:]
text = text.replace("    carrier = carrier_state()\n    debian = []\n    for item in inventory.get(\"debian\") or []:\n        debian.append({\"name\": item.get(\"name\"), \"root\": item.get(\"root\"),\n                       \"state\": \"refused\", \"code\": carrier[\"code\"],\n                       \"detail\": carrier[\"detail\"], \"findings\": None, \"prose_strings\": 0})",
                    "    debian = debian_rows(inventory)")
text = text.replace('"debian_refused": [row["name"] for row in debian],',
                    '"debian_refused": [row["name"] for row in debian if row.get("state") != "pass"],')
text = text.replace('    for row in debian:\n        print(f"{row[\'name\']:<28} refused   {row[\'code\']} {row[\'detail\']}")',
                    '    for row in debian:\n        print(f"{row[\'name\']:<28} {row[\'state\']:<9} strings={row[\'prose_strings\']:>5} "\n'
                    '              f"findings={row[\'findings\']:>5} sha256_match={row.get(\'sha256_matches\')}")')
SWEEP.write_text(text, encoding="utf-8", newline="\n")
print("patched", SWEEP)
