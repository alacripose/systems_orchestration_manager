from __future__ import annotations
import importlib.util, json, pathlib, shutil, subprocess, sys
sys.path.insert(0, "/mnt/f/Documents/prose-fundamentals/tools")
from blake3_pure import blake3
OFFICE = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager")
WT = OFFICE / "lives/ember/lifestream-restore"
BASE = WT / "probes/T-EMBER-0008"
GATE = pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
PIN = "blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a"
def bd(b): return "blake3:" + blake3(b).hexdigest()
def df(p): return bd(pathlib.Path(p).read_bytes())
def load_gate():
    spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def git(args):
    return subprocess.run(["git", "-C", str(OFFICE)] + args, capture_output=True, timeout=120)
def cat_batch(oids):
    uniq = list(dict.fromkeys(oids))
    if not uniq: return {}
    p = subprocess.run(["git", "-C", str(OFFICE), "cat-file", "--batch"], input=("\n".join(uniq) + "\n").encode(), capture_output=True, timeout=180)
    out = p.stdout; pos = 0; res = {}
    for oid in uniq:
        nl = out.find(b"\n", pos); header = out[pos:nl].decode("utf-8", "replace").split(); size = int(header[2]); pos = nl + 1; data = out[pos:pos + size]; pos += size + 1; res[oid] = data
    return res
def walk_order(entries, prune):
    tree = {}; children = {}
    for p, oid in entries:
        parts = p.split("/"); d = "/".join(parts[:-1]); tree.setdefault(d, []).append((parts[-1], p, oid))
        for i in range(len(parts) - 1):
            par = "/".join(parts[:i]); children.setdefault(par, set()).add(parts[i])
    def rec(d):
        out = [(p, oid) for _, p, oid in sorted(tree.get(d, []), key=lambda x: x[0].upper())]
        for sub in sorted(children.get(d, set()), key=str.upper):
            if sub.lower() in prune: continue
            cd = (d + "/" + sub) if d else sub
            out.extend(rec(cd))
        return out
    return rec("")
def main():
    gd = df(GATE)
    if gd != PIN:
        print(json.dumps({"state": "refused", "failed_fields": ["pin:moved:" + gd]})); return 1
    lb = (BASE / "branch-list.txt").read_text(encoding="utf-8")
    lbd = bd((BASE / "branch-list.txt").read_bytes())
    branches = [tuple(line.split("\t", 1)) for line in lb.splitlines() if line.strip()]
    results = BASE / "results"; results.mkdir(parents=True, exist_ok=True)
    workroot = BASE / "work"
    if workroot.exists(): shutil.rmtree(workroot)
    cacheroot = BASE / "cache"
    if cacheroot.exists(): shutil.rmtree(cacheroot)
    cacheroot.mkdir(parents=True, exist_ok=True)
    gm = load_gate(); prep = {}; measurements = {}; rows = []
    for name, head in branches:
        head = head.strip()
        if head not in measurements:
            m = {"state": "refused", "findings": 0, "files_walked": 0, "prose_strings_read": 0, "floor": 1, "gate_digest": "", "files": {}, "writer_changed": [], "failed_fields": [], "gate": {}}
            try:
                r = git(["ls-tree", "-r", "-z", head])
                if r.returncode != 0:
                    err = r.stderr.decode("utf-8", "replace").strip().splitlines()
                    m["failed_fields"].append("branch:ls-tree-failed:" + (err[0] if err else str(r.returncode)))
                else:
                    entries = []
                    for item in r.stdout.split(b"\x00"):
                        if not item: continue
                        meta, path = item.split(b"\t", 1)
                        parts = meta.decode().split()
                        if len(parts) >= 3 and parts[1] == "blob":
                            pth = path.decode("utf-8", "replace")
                            if pth.lower().endswith(".md"): entries.append((pth, parts[2]))
                    if not entries:
                        m["failed_fields"].append("branch:no-prose-files")
                    else:
                        def kind_of(pth): return "AGENTS" if pathlib.PurePosixPath(pth).name == "AGENTS.md" else "MD"
                        needs = []
                        for pth, oid in entries:
                            key = (oid, kind_of(pth))
                            if key not in prep and key not in needs: needs.append(key)
                        if needs:
                            data_map = cat_batch([k[0] for k in needs])
                            for oid, kind in needs:
                                data = data_map[oid]; b3 = bd(data)
                                try:
                                    w = gm.rewrite(data.decode("utf-8"))
                                    changed = bool(w.get("changed")); after = w["after"].encode("utf-8")
                                except Exception:
                                    changed = False; after = data
                                cf = (cacheroot / "agents" / oid / "AGENTS.md") if kind == "AGENTS" else (cacheroot / "blobs" / (oid + ".md"))
                                cf.parent.mkdir(parents=True, exist_ok=True); cf.write_bytes(after)
                                found, counted, read = gm.scan_file(cf)
                                prep[(oid, kind)] = {"b3": b3, "changed": changed, "found": found, "counted": counted, "read": read, "size": len(after)}
                        info_by_path = {}; files_b3 = {}
                        for pth, oid in entries:
                            info = prep[(oid, kind_of(pth))]; info_by_path[pth] = info; files_b3[pth] = info["b3"]
                            if info["changed"]: m["writer_changed"].append(pth)
                        m["files"] = files_b3
                        ordered = walk_order(entries, gm.PRUNE)
                        files = 0; prose_files = 0; copy_strings = 0; prose_strings = 0; total = 0; capped = False; skipped_large = 0; sample = []
                        for pth, oid in ordered:
                            if files >= gm.MAX_FILES_PER_PROJECT:
                                capped = True; break
                            info = info_by_path[pth]
                            if info["size"] > gm.MAX_FILE_BYTES:
                                skipped_large += 1; continue
                            files += 1; prose_files += 1
                            found = info["found"]; copy_strings += info["counted"]; prose_strings += info["read"]; total += len(found)
                            for number, code, detail in found[:6]:
                                if len(sample) < 40:
                                    sample.append({"file": pth, "line": number, "code": code, "detail": detail})
                        rootstr = str(BASE / "work" / head[:12])
                        partial = capped or skipped_large > 0
                        if prose_files == 0:
                            report = {"root": rootstr, "state": "no-prose", "code": "no-prose-surface", "partial": partial, "files": files, "prose_files": 0, "prose_strings": 0, "copy_strings": 0, "floor": 1, "findings": 0, "sample": [], "capped": capped, "skipped_large": skipped_large}
                        elif prose_strings < 1:
                            report = {"root": rootstr, "state": "refused", "code": "gate-blinded", "prose_files": prose_files, "prose_strings": prose_strings, "partial": partial, "files": files, "copy_strings": copy_strings, "floor": 1, "findings": total, "sample": sample, "capped": capped, "skipped_large": skipped_large}
                        else:
                            report = {"root": rootstr, "state": "pass" if total == 0 else "refused", "code": "" if total == 0 else "prose-refused", "prose_files": prose_files, "prose_strings": prose_strings, "partial": partial, "files": files, "copy_strings": copy_strings, "floor": 1, "findings": total, "sample": sample, "capped": capped, "skipped_large": skipped_large}
                        m["gate"] = report; m["gate_digest"] = bd((json.dumps(report, indent=2) + "\n").encode("utf-8"))
                        m["findings"] = report.get("findings", 0); m["files_walked"] = report.get("files", 0); m["prose_strings_read"] = report.get("prose_strings", 0)
                        if report.get("state") != "pass":
                            m["failed_fields"].append("gate:state:" + str(report.get("state", "missing")))
                            m["failed_fields"].append("gate:findings:" + str(report.get("findings", 0)))
                        m["state"] = "pass" if not m["failed_fields"] else "refused"
            except Exception as ex:
                m["failed_fields"].append("branch:error:" + type(ex).__name__)
            measurements[head] = m
        base = measurements[head]; slug = name.replace("/", "__"); run = "branch-" + slug
        out = {"ticket": "T-EMBER-0008", "run": run, "branch": name, "head_at_run_time": head, "program": "T-EMBER-0008 branch_runner over T-EMBER-0007 runner engine", "program_digest": df(pathlib.Path(__file__)), "pin": PIN, "branch_list_digest": lbd}
        out.update({"state": base["state"], "findings": base["findings"], "files_walked": base["files_walked"], "prose_strings_read": base["prose_strings_read"], "floor": base["floor"], "gate_digest": base["gate_digest"], "files": base["files"], "writer_changed": base["writer_changed"], "failed_fields": base["failed_fields"], "gate": base["gate"]})
        rp = results / (slug + ".result.json")
        out["result_claim"] = "prose-run-result|" + str(rp).replace("/mnt/f/", "F:/") + "|" + df(pathlib.Path(__file__)) + "|T-EMBER-0008|" + run + "|" + "|".join(k + "=" + v for k, v in sorted(out["files"].items()))
        rp.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        rows.append({"branch": name, "head": head, "state": out["state"], "findings": out["findings"], "files_walked": out["files_walked"], "prose_strings_read": out["prose_strings_read"], "gate_digest": out["gate_digest"], "result_path": str(rp).replace("/mnt/f/", "F:/"), "result_digest": df(rp), "failed_fields": out["failed_fields"]})
    rows.sort(key=lambda r: (-r["findings"], r["branch"]))
    manifest = {"ticket": "T-EMBER-0008", "branch_list_digest": lbd, "pin": PIN, "program_digest": df(pathlib.Path(__file__)), "count": len(rows), "rows": rows}
    mp = BASE / "measurements.json"; mp.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if cacheroot.exists(): shutil.rmtree(cacheroot, ignore_errors=True)
    if workroot.exists(): shutil.rmtree(workroot, ignore_errors=True)
    print(json.dumps({"state": "pass", "count": len(rows), "branch_list_digest": lbd, "program_digest": manifest["program_digest"], "measurements_digest": df(mp), "top": rows[:5]}, indent=2))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
