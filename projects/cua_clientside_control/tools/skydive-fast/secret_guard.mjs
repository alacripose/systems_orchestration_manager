// Staged-diff secret guard for the fast cursor path.
// Reads tools/skydive-fast/secret-patterns.json, scans git diff --cached -U0 added lines
// and staged file names, and refuses with file and line when a secret shape is present.
// It never prints the matched value.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DEFAULT_PATTERNS = path.join(HERE, 'secret-patterns.json');

export function loadPatterns(file = DEFAULT_PATTERNS) {
    const data = JSON.parse(fs.readFileSync(file, 'utf8'));
    const patterns = (data.patterns || []).map((row) => ({
        id: String(row.id || ''),
        regex: new RegExp(String(row.regex || ''), row.flags === undefined ? '' : String(row.flags)),
        description: String(row.description || ''),
        excludePathRegex: row.excludePathRegex ? new RegExp(String(row.excludePathRegex)) : null,
    }));
    const blockedExtensions = (data.blockedExtensions || []).map((ext) => String(ext).toLowerCase());
    return { patterns, blockedExtensions };
}

// Parse one unified diff and return added lines with their file and line in the new file.
export function addedLinesFromDiff(diffText) {
    const lines = String(diffText || '').split(/\r?\n/);
    const added = [];
    let file = null;
    let nextLine = 0;
    for (const raw of lines) {
        if (raw.startsWith('+++ ')) {
            const target = raw.slice(4).trim();
            file = target === '/dev/null' ? null : target.replace(/^b\//, '');
            continue;
        }
        if (raw.startsWith('--- ') || raw.startsWith('diff --git ')) continue;
        const hunk = raw.match(/^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@/);
        if (hunk) {
            nextLine = Number(hunk[1]);
            continue;
        }
        if (file === null) continue;
        if (raw.startsWith('+') && !raw.startsWith('+++')) {
            added.push({ file, line: nextLine, text: raw.slice(1) });
            nextLine += 1;
        } else if (raw.startsWith('-') && !raw.startsWith('---')) {
            // A removed line does not advance the new-file line counter.
        } else {
            nextLine += 1;
        }
    }
    return added;
}

export function scanAddedLines(added, patterns) {
    const findings = [];
    for (const entry of added) {
        for (const pattern of patterns) {
            if (pattern.excludePathRegex && pattern.excludePathRegex.test(entry.file)) continue;
            if (pattern.regex.test(entry.text)) {
                findings.push({
                    file: entry.file,
                    line: entry.line,
                    pattern: pattern.id,
                    description: pattern.description,
                });
            }
        }
    }
    return findings;
}

export function scanDiff(diffText, patternSet = loadPatterns()) {
    const added = addedLinesFromDiff(diffText);
    const findings = scanAddedLines(added, patternSet.patterns);
    const files = [...new Set(added.map((row) => row.file))];
    return { held: findings.length === 0, added_lines: added.length, scanned_files: files.length, findings };
}

export function scanStaged(root, patternFile = DEFAULT_PATTERNS) {
    const patternSet = loadPatterns(patternFile);
    const cwd = path.resolve(root);
    const diff = spawnSync('git', ['-C', cwd, 'diff', '--cached', '-U0', '--no-color', '--no-ext-diff', '--diff-filter=ACMR'], {
        encoding: 'utf8', timeout: 30000, maxBuffer: 16 * 1024 * 1024,
    });
    if (diff.status !== 0) {
        return {
            held: false,
            route: 'secret-guard',
            action: 'staged',
            refusal: 'secret-guard-git-failed',
            detail: String(diff.stderr || diff.stdout || diff.error || 'git diff --cached failed').trim().slice(0, 300),
        };
    }
    const names = spawnSync('git', ['-C', cwd, 'diff', '--cached', '--name-only', '--diff-filter=ACMR'], {
        encoding: 'utf8', timeout: 30000, maxBuffer: 1024 * 1024,
    });
    const stagedFiles = names.status === 0
        ? String(names.stdout || '').split(/\r?\n/).map((row) => row.trim()).filter(Boolean)
        : [];
    const findings = scanAddedLines(addedLinesFromDiff(diff.stdout), patternSet.patterns);
    for (const file of stagedFiles) {
        const ext = path.extname(file).replace(/^\./, '').toLowerCase();
        if (ext && patternSet.blockedExtensions.includes(ext)) {
            findings.push({
                file,
                line: 1,
                pattern: 'blocked-file-extension',
                description: `a staged file with the blocked .${ext} extension`,
            });
        }
    }
    const held = findings.length === 0;
    return {
        held,
        route: 'secret-guard',
        action: 'staged',
        scanned_files: stagedFiles.length,
        added_lines: addedLinesFromDiff(diff.stdout).length,
        findings,
        refusal: held ? null : 'secret-in-staged-change',
        summary: held
            ? `0 secret findings in ${stagedFiles.length} staged file(s)`
            : `${findings.length} secret finding(s) in staged changes; fix the named file and line before commit`,
    };
}

function parseArgs(argv) {
    const out = { _: [] };
    for (let i = 0; i < argv.length; i++) {
        const word = argv[i];
        if (word.startsWith('--')) {
            const key = word.slice(2).replace(/-/g, '_');
            const next = argv[i + 1];
            if (next === undefined || next.startsWith('--')) out[key] = true;
            else { out[key] = next; i += 1; }
        } else out._.push(word);
    }
    return out;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
    const args = parseArgs(process.argv.slice(2));
    const root = args.project === undefined ? process.cwd() : String(args.project);
    const patternFile = args.patterns === undefined ? DEFAULT_PATTERNS : path.resolve(String(args.patterns));
    const result = scanStaged(root, patternFile);
    process.stdout.write(JSON.stringify(result, null, 2) + '\n');
    process.exit(result.held === true ? 0 : 1);
}
