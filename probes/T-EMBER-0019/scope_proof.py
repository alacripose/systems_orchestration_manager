import collections, hashlib, importlib.util, json, pathlib, re, subprocess
OFF = pathlib.Path("/mnt/f/Documents/systems_orchestration_manager")
HERE = OFF / "probes/T-EMBER-0019"
WT = OFF / "lives/ember/t-ember-0019-scope"
GATE = pathlib.Path("/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py")
PIN = "3de8be73c521526792cc28bd4ebb726b8dbbe13e"
GATE_SHA = hashlib.sha256(GATE.read_bytes()).hexdigest()
spec = importlib.util.spec_from_file_location("g", str(GATE))
gm = importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
class FP:
    def __init__(self, t, rel):
        self.t = t
        pp = pathlib.PurePosixPath(rel)
        self.suffix = pp.suffix or ".md"; self.name = pp.name; self.stem = pp.stem; self.parts = pp.parts
    def read_text(self, encoding=None, errors=None): return self.t
def norm(code):
    if code.startswith("sentence-budget"): return "sentence-budget"
    if code.startswith("paragraph-budget"): return "paragraph-budget"
    if code.startswith("word:"): return "word-choice"
    return code
def scan_text(t, rel):
    after = gm.rewrite(t)["after"]
    found, counted, read = gm.scan_file(FP(after, rel))
    return collections.Counter(norm(code) for n, code, d in found), read
gline = ((WT / ".git").read_text(encoding="utf-8").strip().split("gitdir:", 1)[1].strip())
gp = gline.replace("F:/", "/mnt/f/").replace("\\", "/")
GIT = ["git", "-c", "safe.directory=*", "-c", "core.autocrlf=false", "--git-dir", gp, "--work-tree", str(WT)]
ls = subprocess.run(GIT + ["ls-files", "-z"], capture_output=True).stdout.decode().split("\x00")
ls = [x for x in ls if x]
def scope_group(rel):
    if rel.startswith("docs/"): return "docs/"
    if rel.startswith("prompts/"): return "prompts/"
    if rel.startswith("tickets/"): return "tickets/"
    if rel.startswith("logs/investigations/"): return "logs/investigations/"
    m = re.match(r"^(projects/[^/]+/reports)/", rel)
    if m: return m.group(1) + "/"
    return "(other)"
def in_scope_path(rel):
    if not rel.lower().endswith(".md"): return False
    g = scope_group(rel)
    if g in ("docs/", "prompts/", "logs/investigations/"): return True
    return bool(re.match(r"^projects/[^/]+/reports/", rel))
new_paths = sorted(x for x in ls if in_scope_path(x))
wt_ticket = "tickets/T-EMBER-0019.md"
ticket_present = False
base = json.loads((WT / "probes/T-EMBER-0011/baseline.json").read_text(encoding="utf-8"))
base_files = base["files"]
base_paths = sorted(base_files.keys())
(HERE / "old-scope-paths.txt").write_text("\n".join(base_paths) + "\n", encoding="utf-8")
(HERE / "new-scope-paths.txt").write_text("\n".join(new_paths) + "\n", encoding="utf-8")
base_group = collections.defaultdict(lambda: {"files": 0, "evidence-missing": 0, "number-unsourced": 0})
for rel, vals in base_files.items():
    g = scope_group(rel)
    if g in ("(other)", "tickets/"): continue
    base_group[g]["files"] += 1
    base_group[g]["evidence-missing"] += int(vals.get("evidence-missing", 0))
    base_group[g]["number-unsourced"] += int(vals.get("number-unsourced", 0))
def run_gate(paths_file, out_name):
    cmd = ["/usr/bin/python3", str(WT / "tools/prose_check.py"), "--baseline", str(WT / "probes/T-EMBER-0011/baseline.json"), "--paths-file", str(paths_file)]
    r = subprocess.run(cmd, cwd=str(WT), capture_output=True, text=True)
    (HERE / out_name).write_text(r.stdout, encoding="utf-8")
    text = r.stdout
    try:
        data = json.loads(text)
    except Exception:
        idx = text.find("\n{\n")
        try: data = json.loads(text[idx + 1:] if idx >= 0 else text)
        except Exception: data = {"parse_error": text[:500]}
    refusal_lines = [ln for ln in r.stdout.splitlines() if ln.startswith("prose-baseline-refused:")]
    refusal_files = sorted({ln.split("file=", 1)[1].split(" rule=", 1)[0] for ln in refusal_lines if "file=" in ln and " rule=" in ln})
    refusal_rules = collections.Counter(ln.split(" rule=", 1)[1].split(" ", 1)[0] for ln in refusal_lines if " rule=" in ln)
    by_lines = collections.Counter()
    by_files = collections.defaultdict(set)
    marker = "/t-ember-0019-scope/"
    for ln in refusal_lines:
        if "file=" in ln and " rule=" in ln:
            fp = ln.split("file=", 1)[1].split(" rule=", 1)[0].replace("\\", "/")
            rel = fp.split(marker, 1)[1] if marker in fp else fp
            g = scope_group(rel)
            by_lines[g] += 1
            by_files[g].add(rel)
    return {"cmd": cmd, "exit": r.returncode, "stderr": r.stderr, "stdout_bytes": len(r.stdout.encode("utf-8")), "stdout_sha256": hashlib.sha256(r.stdout.encode("utf-8")).hexdigest(), "refusal_lines": len(refusal_lines), "refusal_files": len(refusal_files), "refusal_lines_by_group": dict(sorted(by_lines.items())), "refusal_files_by_group": {k: len(v) for k, v in sorted(by_files.items())}, "refusal_rules": dict(refusal_rules), "result": data}
old_run = run_gate(HERE / "old-scope-paths.txt", "old-scope-gate.json")
new_run = run_gate(HERE / "new-scope-paths.txt", "new-scope-gate.json")
new_stats = collections.defaultdict(lambda: {"files": 0, "evidence-missing": 0, "number-unsourced": 0, "all_findings": 0, "prose_strings": 0})
new_rows_with_findings = []
for rel in new_paths:
    p = WT / rel
    raw = p.read_text(encoding="utf-8", errors="replace")
    c, read = scan_text(raw, rel)
    g = scope_group(rel); st = new_stats[g]
    st["files"] += 1
    st["evidence-missing"] += int(c.get("evidence-missing", 0))
    st["number-unsourced"] += int(c.get("number-unsourced", 0))
    st["all_findings"] += int(sum(c.values()))
    st["prose_strings"] += int(read)
    if c.get("evidence-missing", 0) or c.get("number-unsourced", 0):
        new_rows_with_findings.append({"path": rel, "evidence-missing": int(c.get("evidence-missing", 0)), "number-unsourced": int(c.get("number-unsourced", 0))})
raw_table = json.loads((HERE / "gate-table-raw.json").read_text(encoding="utf-8"))
RULES = {
    "R1": ("hand-written", "path rule: tracked Markdown under docs/ (reader-facing document)"),
    "R2": ("hand-written", "path rule: tracked Markdown under prompts/ (reader-facing prompt)"),
    "R3": ("generated/machine-record", "record directory: tickets/ (ticket records excluded by the same rule as logs/authority/; contract clause 42)"),
    "R4": ("hand-written", "path rule: tracked Markdown under projects/<name>/reports/ (project report)"),
    "R5": ("hand-written", "path rule: tracked Markdown under logs/investigations/ (reader-facing investigation; holds REPORT.md)"),
    "R6": ("hand-written", "path rule: tracked Markdown under projects/<name>/ outside reports/ (project doc out of scope)"),
    "R7": ("generated/machine-record", "path rule: evidence/ (evidence record; contract clause 41)"),
    "R8": ("generated/machine-record", "path rule: logs/authority/ (authority rows/transcripts; brief exclusion; contract clause 42)"),
    "R9": ("generated/machine-record", "path rule: logs/tickets/ (ticket log archive, out of scope)"),
    "R10": ("generated/machine-record", "path rule: orchestration-devkit/ (tool source and evidence tree; clauses 9 and 12)"),
    "R11": ("generated/machine-record", "path rule: probes/ (capture/probe output; brief names *.out, *.claim, *.json under probes/)"),
    "R12": ("generated/machine-record", "path rule: reports/ (generated report output; .gitignore:70:/reports/)"),
    "R13": ("generated/machine-record", "path rule: projects/prose-audit/ (audit fixture corpus, not a reader-facing report)"),
    "R14": ("default", "path rule: Markdown is a document; other suffix is a machine record; path outside scope"),
}
def classify(rel):
    if rel.startswith("docs/"): return "R1"
    if rel.startswith("prompts/"): return "R2"
    if rel.startswith("tickets/"): return "R3"
    if rel.startswith("logs/investigations/"): return "R5"
    if rel.startswith("projects/prose-audit/"): return "R13"
    if re.match(r"^projects/[^/]+/reports/", rel): return "R4"
    if rel.startswith("projects/"): return "R6"
    if rel.startswith("evidence/"): return "R7"
    if rel.startswith("logs/authority/"): return "R8"
    if rel.startswith("logs/tickets/"): return "R9"
    if rel.startswith("orchestration-devkit/"): return "R10"
    if rel.startswith("probes/"): return "R11"
    if rel.startswith("reports/"): return "R12"
    return "R14"
table = []
for r in raw_table["rows"]:
    rid = classify(r["path"]); kind, text = RULES[rid]
    if rid == "R14": kind = "hand-written" if r["path"].lower().endswith(".md") else "generated/machine-record"
    parts = r["path"].split("/")
    table.append({"path": r["path"], "top_level_directory": parts[0], "directory": "/".join(parts[:-1]) or "(root)", "tracked": bool(r["tracked"]), "gitignore_covered": bool(r["ignored"]), "gitignore_rule": r.get("ignore_rule", ""), "kind": kind, "rule_id": rid, "rule": text,     "in_scope": rid in ("R1", "R2", "R4", "R5"), "evidence-missing": int(r.get("evidence-missing", 0)), "number-unsourced": int(r.get("number-unsourced", 0)), "bytes": int(r.get("bytes", 0))})
table_out = {"schema": "popit.scope-table/1", "source": "gate-table-raw.json scan of the T-0019 baseline list of 333 files", "rows": len(table), "rules": {k: {"kind": v[0], "rule": v[1]} for k, v in RULES.items()}, "files": table}
(HERE / "scope-table.json").write_text(json.dumps(table_out, indent=1), encoding="utf-8")
groups = collections.defaultdict(list)
for r in table: groups[r["directory"]].append(r)
md = ["# T-EMBER-0019 scope table", "", "Every file in the old baseline list (333 files) that carries `evidence-missing` or `number-unsourced`, from the gate scan.", "", "Decision rules:"]
for rid in sorted(RULES, key=lambda x: int(x[1:])):
    md.append(f"- `{rid}` {RULES[rid][0]}: {RULES[rid][1]}.")
md += ["", "| Directory group | Files | EM | NU | Generated | Hand-written | In scope | Ignored |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
for d in sorted(groups):
    rs = groups[d]
    md.append(f"| `{d}` | {len(rs)} | {sum(x['evidence-missing'] for x in rs)} | {sum(x['number-unsourced'] for x in rs)} | {sum(1 for x in rs if x['kind']!='hand-written')} | {sum(1 for x in rs if x['kind']=='hand-written')} | {sum(1 for x in rs if x['in_scope'])} | {sum(1 for x in rs if x['gitignore_covered'])} |")
md.append("")
for d in sorted(groups):
    md += [f"## `{d}` ({len(groups[d])} files)", "", "| Path | Top dir | Tracked | .gitignore coverage | Kind and rule | In scope | EM | NU | Bytes |", "| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |"]
    for x in sorted(groups[d], key=lambda y: y["path"]):
        ign = f"ignored: `{x['gitignore_rule']}`" if x["gitignore_covered"] else "not ignored"
        md.append(f"| `{x['path']}` | `{x['top_level_directory']}` | {'tracked' if x['tracked'] else 'untracked'} | {ign} | {x['kind']} `{x['rule_id']}` | {'in' if x['in_scope'] else 'out'} | {x['evidence-missing']} | {x['number-unsourced']} | {x['bytes']} |")
    md.append("")
(HERE / "scope-table.md").write_text("\n".join(md) + "\n", encoding="utf-8")
def gate_summary(run, result_file):
    res = run["result"]
    return {"exit": run["exit"], "stderr": run["stderr"], "prose_files": res.get("prose_files"), "prose_strings": res.get("prose_strings"), "findings": res.get("findings"), "higher": len(res.get("higher", [])), "new_entries_list_len": len(res.get("new_entries", [])), "new_entries_capped_at_50": len(res.get("new_entries", [])) >= 50, "refusal_lines": run["refusal_lines"], "refusal_files": run["refusal_files"], "refusal_lines_by_group": run.get("refusal_lines_by_group", {}), "refusal_files_by_group": run.get("refusal_files_by_group", {}), "refusal_rules": run["refusal_rules"], "paragraph_guard": len(res.get("paragraph_guard", [])), "unreadable": res.get("unreadable"), "state": res.get("state"), "result_file": result_file, "stdout_bytes": run["stdout_bytes"], "stdout_sha256": run["stdout_sha256"], "gate_reported_pin": res.get("pin"), "gate_reported_sha256": res.get("sha256")}
summary = {
    "schema": "popit.scope-proof/1",
    "scope_directories": ["docs/", "prompts/", "projects/<name>/reports/", "logs/investigations/"],
    "excluded_not_scanned": ["tickets/ (record directory, same rule as logs/authority/)", "logs/authority/", "probes/ outputs", "evidence/", "orchestration-devkit/", "reports/", "projects/prose-audit/", "logs/tickets/", "project Markdown outside projects/*/reports/", "non-Markdown files"],
    "globals": {"gate_path": str(GATE), "gate_sha256": GATE_SHA, "pin_expected": PIN, "wt": str(WT)},
    "baseline": {"files": len(base_files), "rows_with_findings": len(table), "totals_all_333": {r: sum(int(v.get(r, 0)) for v in base_files.values()) for r in ("evidence-missing", "number-unsourced")}, "in_scope_baseline_files": sum(v["files"] for v in base_group.values()), "in_scope_baseline_groups": {k: dict(v) for k, v in sorted(base_group.items())}},
    "old_scope": {"paths_file": "probes/T-EMBER-0019/old-scope-paths.txt", "paths": len(base_paths), **gate_summary(old_run, "probes/T-EMBER-0019/old-scope-gate.json")},
    "new_scope": {"paths_file": "probes/T-EMBER-0019/new-scope-paths.txt", "paths": len(new_paths), "ticket_present_in_wt": ticket_present, **gate_summary(new_run, "probes/T-EMBER-0019/new-scope-gate.json")},
    "new_scope_selected_by_group": {k: v["files"] for k, v in sorted(new_stats.items())},
    "new_scope_rule_counts_by_group": {k: {"files": v["files"], "evidence-missing": v["evidence-missing"], "number-unsourced": v["number-unsourced"], "all_findings": v["all_findings"], "prose_strings": v["prose_strings"]} for k, v in sorted(new_stats.items())},
    "new_scope_total": {r: sum(v[r] for v in new_stats.values()) for r in ("files", "evidence-missing", "number-unsourced", "all_findings", "prose_strings")},
    "new_scope_rows_with_either_rule": len(new_rows_with_findings),
    "new_scope_rule_rows": new_rows_with_findings,
    "table": {"rows": len(table), "generated_rows": sum(1 for x in table if x["kind"] != "hand-written"), "hand_written_rows": sum(1 for x in table if x["kind"] == "hand-written"), "in_scope_rows": sum(1 for x in table if x["in_scope"]), "out_of_scope_rows": sum(1 for x in table if not x["in_scope"]), "tracked_rows": sum(1 for x in table if x["tracked"]), "ignored_rows": sum(1 for x in table if x["gitignore_covered"]), "group_count": len(groups), "by_rule": dict(collections.Counter(x["rule_id"] for x in table))},
}
(HERE / "scope-proof-summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
payload = json.dumps({"gate_sha256": GATE_SHA, "old": summary["old_scope"], "new": summary["new_scope"], "new_total": summary["new_scope_total"], "new_by_group": summary["new_scope_rule_counts_by_group"], "new_selected": summary["new_scope_selected_by_group"], "new_rule_rows": len(new_rows_with_findings), "table": summary["table"], "baseline_in_scope": summary["baseline"]["in_scope_baseline_groups"]}, indent=1)
(HERE / "scope-proof-final.out").write_text(payload + "\n", encoding="utf-8")
print(payload)
