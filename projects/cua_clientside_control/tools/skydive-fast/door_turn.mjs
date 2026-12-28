// Door turn (Wick fast branch): one turn of the cursor door loop.
//
//   node tools/skydive-fast/door_turn.mjs --agent Wick --turn door-turn-1 [--project <dir>] [--probe page_act]
//
// It runs the real door page-act route (`devkit-example cua --act page --probe page_act`, signing the
// cua-page claim with the two family keys), reads the door receipt it wrote, and calls the agent's
// own fast surface with `act_follow` once. That one call takes one screen read under the agent's own
// name, moves the agent's cursor to the page point the door act read or pressed, and shows a short
// bubble saying what it did. The act and the cursor position are written together in the follow
// record (session turns/<turn>.follow.json). Prints one JSON object. Exit 0 when held.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const CLIENT = path.join(HERE, 'client.mjs');
const ROOT = process.env.DEVKIT_ROOT || 'F:/Documents/systems_orchestration_manager';
const DOOR = process.env.SKYDIVE_DOOR || path.join(ROOT, 'orchestration-devkit', 'target', 'release', 'devkit-example.exe');
const KEY_A = process.env.SKYDIVE_KEY_A || path.join(ROOT, 'keys', 'release-a.key');
const KEY_B = process.env.SKYDIVE_KEY_B || path.join(ROOT, 'keys', 'release-b.key');
const TICKET = process.env.SKYDIVE_TICKET || 'T-BUFFY-0046 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager';

function parseArgs(argv) {
    const out = { _: [] };
    for (let i = 0; i < argv.length; i++) {
        const w = argv[i];
        if (w.startsWith('--')) {
            const key = w.slice(2).replace(/-/g, '_');
            const next = argv[i + 1];
            if (next === undefined || next.startsWith('--')) out[key] = true;
            else { out[key] = next; i += 1; }
        } else out._.push(w);
    }
    return out;
}

function main() {
    const args = parseArgs(process.argv.slice(2));
    const agent = String(args.agent || '').trim();
    const turn = String(args.turn || '').trim().replace(/[^A-Za-z0-9._-]/g, '-');
    const probe = String(args.probe || 'page_act');
    const repo = path.resolve(String(args.project || process.env.SKYDIVE_PROJECT_ROOT || process.cwd()));
    const action = String(args.action || 'Read the page and pressed');
    if (!agent) { console.log(JSON.stringify({ held: false, refusal: 'agent-absent', detail: 'pass --agent <name>' })); process.exit(1); }
    if (!turn) { console.log(JSON.stringify({ held: false, refusal: 'turn-absent', detail: 'pass --turn <id>' })); process.exit(1); }
    const sessDir = path.join(repo, 'logs', 'stream-fast', 'sessions', agent.toLowerCase());
    let session = null;
    try { session = JSON.parse(fs.readFileSync(path.join(sessDir, 'session.json'), 'utf8')); } catch {}
    if (!session || !session.port) {
        console.log(JSON.stringify({ held: false, refusal: 'session-absent', detail: `no launcher session for ${agent} at ${sessDir}; run cursor.mjs start --name ${agent}` }));
        process.exit(1);
    }
    const doorDir = path.join(sessDir, 'door');
    fs.mkdirSync(doorDir, { recursive: true });

    // 1. Sign the door claim for the page act and run the real door route.
    const claim = `cua-page|${probe}|${TICKET}`;
    const claimFile = path.join(doorDir, `${turn}.claim.txt`);
    fs.writeFileSync(claimFile, claim, 'utf8');
    const sign = spawnSync(DOOR, ['envelope', 'sign', claimFile, KEY_A, KEY_B], { cwd: ROOT, env: { ...process.env, DEVKIT_ROOT: ROOT }, encoding: 'utf8', timeout: 30000 });
    if (sign.status !== 0) {
        console.log(JSON.stringify({ held: false, refusal: 'door-sign-failed', detail: (sign.stderr || sign.stdout || '').trim().slice(0, 300) }));
        process.exit(1);
    }
    const proof = String(sign.stdout || '').trim();
    fs.writeFileSync(path.join(doorDir, `${turn}.proof.json`), proof, 'utf8');
    const door = spawnSync(DOOR, ['cua', '--act', 'page', '--probe', probe, '--ticket', TICKET, '--proof', proof], {
        cwd: ROOT, env: { ...process.env, DEVKIT_ROOT: ROOT }, encoding: 'utf8', timeout: 180000,
    });
    let doorResult = null;
    try { doorResult = JSON.parse((door.stdout || '').trim()); } catch {}
    if (!doorResult) {
        console.log(JSON.stringify({ held: false, refusal: 'door-answer-not-json', detail: String(door.stdout || door.stderr || '').trim().slice(0, 400) }));
        process.exit(1);
    }
    fs.writeFileSync(path.join(doorDir, `${turn}.door.json`), JSON.stringify(doorResult, null, 2), 'utf8');
    if (doorResult.held !== true) {
        console.log(JSON.stringify({ held: false, refusal: doorResult.refusal || 'door-page-act-refused', door: doorResult }));
        process.exit(1);
    }

    // 2. Read the receipt the door wrote: the page point read and the point selected (pressed).
    const receiptPath = path.join(ROOT, String(doorResult.receipt || '').replace(/\//g, path.sep));
    let receipt = null;
    try { receipt = JSON.parse(fs.readFileSync(receiptPath, 'utf8')); } catch {}
    if (!receipt) {
        console.log(JSON.stringify({ held: false, refusal: 'door-receipt-absent', detail: `the door named ${doorResult.receipt} but it is not readable at ${receiptPath}`, door: doorResult }));
        process.exit(1);
    }
    const halos = Array.isArray(receipt.halos) ? receipt.halos : [];
    const selected = halos.find((h) => h && h.selected) || halos[halos.length - 1];
    const last = halos[halos.length - 1];
    if (!selected) {
        console.log(JSON.stringify({ held: false, refusal: 'door-receipt-no-halo', detail: 'the page act receipt carries no halo samples', door: doorResult }));
        process.exit(1);
    }
    const viewport = Array.isArray(receipt.viewport) ? receipt.viewport : [1280, 720];
    const act = {
        route: String(doorResult.route || 'cua'),
        act: 'page',
        probe,
        ticket: TICKET,
        receipt: String(doorResult.receipt || ''),
        receipt_digest: String(doorResult.receipt_digest || ''),
        held: doorResult.held === true,
        page_acted: doorResult.page_acted === true,
        frames_received: doorResult.frames_received == null ? null : doorResult.frames_received,
        moves_sent: doorResult.moves_sent == null ? null : doorResult.moves_sent,
        elapsed_ms: doorResult.elapsed_ms == null ? null : doorResult.elapsed_ms,
        verdict: doorResult.verdict || null,
        viewport_width: viewport[0],
        viewport_height: viewport[1],
        halo_count: halos.length,
        selected_halo: { move_index: selected.move_index, page_x: selected.page_x, page_y: selected.page_y, selected: !!selected.selected },
        last_halo: last ? { move_index: last.move_index, page_x: last.page_x, page_y: last.page_y } : null,
    };

    // 3. One act_follow call on the agent's own session: read, move cursor to the pressed point, bubble.
    const followArgs = {
        agent,
        turn,
        page_x: selected.page_x,
        page_y: selected.page_y,
        viewport_width: viewport[0],
        viewport_height: viewport[1],
        action,
        ttl_seconds: args.ttl_seconds === undefined ? 120 : Number(args.ttl_seconds),
        act,
    };
    const follow = spawnSync(process.execPath, [CLIENT, 'call', 'act_follow', JSON.stringify(followArgs), '--project', repo], {
        cwd: repo,
        encoding: 'utf8',
        timeout: 120000,
        env: {
            ...process.env,
            DEVKIT_ROOT: ROOT,
            SKYDIVE_PROJECT_ROOT: repo,
            SKYDIVE_PORT: String(session.port),
            SKYDIVE_STREAM_DIR: session.stream_dir || sessDir,
            SKYDIVE_NO_AUTOSTART: '1',
            SKYDIVE_AUTOSTART: '0',
        },
    });
    let followBody = null;
    try { followBody = JSON.parse((follow.stdout || '').trim()); } catch {}
    const row = {
        schema: 'openlock.skydive-door-turn/1',
        agent,
        turn,
        ran_at: new Date().toISOString(),
        command: 'node tools/skydive-fast/door_turn.mjs --agent ' + agent + ' --turn ' + turn,
        door: {
            route: act.route, act: 'page', probe, ticket: TICKET,
            receipt: act.receipt, receipt_digest: act.receipt_digest,
            held: act.held, page_acted: act.page_acted, frames_received: act.frames_received,
            moves_sent: act.moves_sent, elapsed_ms: act.elapsed_ms, verdict: act.verdict,
            selected_halo: act.selected_halo, last_halo: act.last_halo, halo_count: act.halo_count,
            viewport, exit: door.status,
        },
        follow: followBody,
        held: !!(followBody && followBody.held === true),
    };
    fs.writeFileSync(path.join(doorDir, `${turn}.turn.json`), JSON.stringify(row, null, 2), 'utf8');
    fs.appendFileSync(path.join(doorDir, 'turns.jsonl'), JSON.stringify(row) + '\n', 'utf8');
    console.log(JSON.stringify(row, null, 2));
    process.exit(row.held ? 0 : 1);
}
main();
