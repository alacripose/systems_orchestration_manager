// Two checks for the staged-diff secret guard:
// 1. It catches the exact certutil -p shape that leaked in the second civilian proof.
// 2. It passes a clean proof file that names the password file and never the password.
import { scanDiff, loadPatterns } from './secret_guard.mjs';

const patterns = loadPatterns();
const checks = {};

const leakDiff = [
    'diff --git a/projects/cua_clientside_control/reports/cursor-second-civilian/runbook-proof.json b/projects/cua_clientside_control/reports/cursor-second-civilian/runbook-proof.json',
    '--- a/projects/cua_clientside_control/reports/cursor-second-civilian/runbook-proof.json',
    '+++ b/projects/cua_clientside_control/reports/cursor-second-civilian/runbook-proof.json',
    '@@ -1,0 +1,2 @@',
    '+"command": "certutil -user -f -p \\"demo-leaked-password-20261228\\" -importPFX My logs/edge-certs/family-desk-client.pfx NoRoot"',
    '+"note": "second civilian proof"',
].join('\n');
const leak = scanDiff(leakDiff, patterns);
const leakHit = leak.findings.find((row) =>
    row.file === 'projects/cua_clientside_control/reports/cursor-second-civilian/runbook-proof.json'
    && row.line === 1
    && row.pattern === 'certutil-password-flag');
checks.catches_exact_certutil_shape = leak.held === false && !!leakHit;
checks.catches_exact_certutil_detail = leakHit || null;

const cleanDiff = [
    'diff --git a/projects/cua_clientside_control/reports/cursor-second-civilian/runbook-proof.json b/projects/cua_clientside_control/reports/cursor-second-civilian/runbook-proof.json',
    '--- a/projects/cua_clientside_control/reports/cursor-second-civilian/runbook-proof.json',
    '+++ b/projects/cua_clientside_control/reports/cursor-second-civilian/runbook-proof.json',
    '@@ -1,0 +1,5 @@',
    '+{',
    '+  "pfx_password_file": "lives/wick/T-BUFFY-0045/logs/edge-certs/family-desk-client.pfx.password",',
    '+  "password_value": "<pfx password>",',
    '+  "note": "The proof names the password file, never the password.",',
    '+  "import_command": "certutil -user -f -p \\"$FAMILY_PFX_PASS\\" -importPFX My \\"$PFX_FILE\\" NoRoot"',
    '+}',
].join('\n');
const clean = scanDiff(cleanDiff, patterns);
checks.passes_clean_proof_file = clean.held === true && clean.findings.length === 0;
checks.clean_findings = clean.findings;

const held = checks.catches_exact_certutil_shape && checks.passes_clean_proof_file;
const out = {
    schema: 'openlock.skydive-secret-guard-test/1',
    held,
    checks,
    patterns_file: 'tools/skydive-fast/secret-patterns.json',
};
process.stdout.write(JSON.stringify(out, null, 2) + '\n');
process.exit(held ? 0 : 1);
