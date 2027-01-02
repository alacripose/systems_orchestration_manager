// Open one desktop Edge window on a Skydive cursor room page with a throwaway profile.
// This is the route for a proof window on this machine, not the general trust route.
// The scoped SPKI pin below trusts only the family-desk server certificate; the family
// client certificate must already sit in the Windows CurrentUser My store. A fresh
// empty profile is made for every launch, so an old tab never opens again. The native
// certificate picker is a manual step: a person selects family-desk-client and clicks OK.
//
//   node tools/skydive-fast/open_window.mjs --url <page_url> [--project <dir>] [--profile-parent <dir>] [--width 1500] [--height 950] [--x 140] [--y 50]
//
// Prints one JSON object with held, pid, profile, url and args.
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const FAMILY_DESK_SPKI = 'r5jA7HNcHH/fCL6vjC9tU03d9oD60sHIecEaPfOaf+g=';

function parseArgs(argv) {
    const out = {};
    for (let i = 0; i < argv.length; i++) {
        const w = argv[i];
        if (w.startsWith('--')) {
            const key = w.slice(2).replace(/-/g, '_');
            const next = argv[i + 1];
            if (next === undefined || next.startsWith('--')) out[key] = true;
            else { out[key] = next; i += 1; }
        }
    }
    return out;
}

function main() {
    const args = parseArgs(process.argv.slice(2));
    const url = args.url === undefined || args.url === true ? '' : String(args.url).trim();
    if (!/^https:\/\/(127\.0\.0\.1|localhost):\d+\//.test(url)) {
        process.stdout.write(JSON.stringify({ held: false, refusal: 'room-url-required', detail: 'pass --url <page_url from cursor.mjs start>' }, null, 2) + '\n');
        process.exit(1);
    }
    if (!fs.existsSync(EDGE)) {
        process.stdout.write(JSON.stringify({ held: false, refusal: 'edge-not-found', detail: EDGE }, null, 2) + '\n');
        process.exit(1);
    }
    const project = path.resolve(String(args.project || process.env.SKYDIVE_PROJECT_ROOT || process.cwd()));
    const parent = path.resolve(String(args.profile_parent || args.profile || path.join(project, 'logs', 'edge-window-profile')));
    const profile = path.join(parent, `run-${Date.now()}-${process.pid}`);
    fs.mkdirSync(profile, { recursive: true });
    const width = Number(args.width || 1500);
    const height = Number(args.height || 950);
    const x = Number(args.x || 140);
    const y = Number(args.y || 50);
    const flags = [
        '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-sync',
        '--disable-features=msEdgeSyncPromo,msEdgeAccountConsistency', '--test-type',
        '--ignore-certificate-errors-spki-list=' + FAMILY_DESK_SPKI,
        '--user-data-dir=' + profile,
        '--window-size=' + width + ',' + height,
        '--window-position=' + x + ',' + y,
        '--new-window', url,
    ];
    const child = spawn(EDGE, flags, { detached: true, stdio: 'ignore', windowsHide: false });
    child.unref();
    const result = { held: true, pid: child.pid, url, profile, edge: EDGE, args: flags };
    process.stdout.write(JSON.stringify(result, null, 2) + '\n');
    process.exit(0);
}
main();
