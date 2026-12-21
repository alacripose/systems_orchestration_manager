#!/usr/bin/env node
// Pull Marlowe's Basement Chat turns and collab rows into the office record.
//
// Every family read and write goes through the devkit door:
//   - Debian reads use a signed debian-run claim for /usr/bin/sqlite3 -readonly.
//   - Record and state writes use door prove-write with two release keys.
//   - Existing record and state reads use door read.
//
// Usage:
//   node lives/ruan/marlowe-watch/probes/marlowe-watch/pull.mjs
//
// The script refuses to invent rows. It appends only rows whose source bytes
// differ from the row already in the record.

import { spawnSync } from "node:child_process";
import path from "node:path";

const ROOT = (process.env.DEVKIT_ROOT || "F:/Documents/systems_orchestration_manager").replace(/\\/g, "/");
const WORKTREE = `${ROOT}/lives/ruan/marlowe-watch`;
const RECORD_REL = "lives/ruan/marlowe-watch/evidence/marlowe-watch";
const CLAIM_REL = "lives/ruan/build/claims/marlowe-watch-claim.txt";
const TICKET_ID = "T-RUAN-0019";
const PROJECT = "systems_orchestration_manager";
const DOOR = `${ROOT}/orchestration-devkit/target/release/devkit-example.exe`;
const KEY_A = `${ROOT}/keys/release-a.key`;
const KEY_B = `${ROOT}/keys/release-b.key`;
const MARKER = `${ROOT}/lives/ruan/build/devkit-marker-office-working.json`;
const HOST = "192.168.0.15";
const LIVE_DB = "/srv/basement-chat/data/chat.db";
const BACKUP_DB = "/srv/basement-chat/data/backups/chat.db.before-probe-purge-20261217T210620Z";

const ENV = {
  ...process.env,
  DEVKIT_ROOT: ROOT,
  DEVKIT_MARKER: MARKER,
  MSYS2_ARG_CONV_EXCL: "*",
};

const COLUMNS =
  "id,state,text,image,reply,error,code,model,partial,attempts,created_at,updated_at,phase,late_error,corrected";
const TURNS_SQL = `select ${COLUMNS} from turns order by created_at, id`;
const COLLAB_SQL =
  "select id,from_agent,to_agent,text,turn,at,origin_body,origin_controller,origin_evidence,speaker from collab order by at, id";

function runDoor(args, input) {
  const result = spawnSync(DOOR, args, {
    cwd: ROOT,
    env: ENV,
    encoding: "utf8",
    input,
    maxBuffer: 128 * 1024 * 1024,
  });
  if (result.error) throw new Error(`door spawn failed: ${result.error.message}`);
  const text = (result.stdout || "").trim();
  let parsed = null;
  if (text.startsWith("{")) {
    // Some door routes print the answer and then its proof as a second JSON object.
    let depth = 0;
    let inString = false;
    let escaped = false;
    let end = -1;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      if (inString) {
        if (escaped) escaped = false;
        else if (ch === "\\") escaped = true;
        else if (ch === '"') inString = false;
        continue;
      }
      if (ch === '"') inString = true;
      else if (ch === "{") depth++;
      else if (ch === "}") {
        depth--;
        if (depth === 0) {
          end = i + 1;
          break;
        }
      }
    }
    if (end > 0) {
      try {
        parsed = JSON.parse(text.slice(0, end));
      } catch {
        parsed = null;
      }
    }
  }
  if (!parsed) {
    throw new Error(
      `door ${args[0]} returned no JSON (exit ${result.status}): ${text.slice(0, 400)} ${(result.stderr || "").slice(0, 400)}`
    );
  }
  return parsed;
}

function hashBytes(input) {
  const result = spawnSync(DOOR, ["hash", "-"], {
    cwd: ROOT,
    env: ENV,
    encoding: "utf8",
    input,
    maxBuffer: 128 * 1024 * 1024,
  });
  if (result.status !== 0) throw new Error(`hash failed: ${(result.stderr || "").slice(0, 300)}`);
  return result.stdout.trim();
}

function hashFile(file) {
  const result = spawnSync(DOOR, ["hash", file], {
    cwd: ROOT,
    env: ENV,
    encoding: "utf8",
    maxBuffer: 8 * 1024 * 1024,
  });
  if (result.status !== 0) throw new Error(`hash file failed ${file}: ${(result.stderr || "").slice(0, 300)}`);
  return result.stdout.trim();
}

const rootAgents = hashFile(`${ROOT}/AGENTS.md`);
const worktreeAgents = hashFile(`${WORKTREE}/AGENTS.md`);
const TBS_ROOT = `${TICKET_ID} agents=${rootAgents}@${PROJECT}`;
const TBS_WORKTREE = `${TICKET_ID} agents=${worktreeAgents}@${PROJECT}`;

function proveWrite(relPath, content, ticket) {
  const result = runDoor(
    [
      "prove-write",
      "--path",
      relPath,
      "--ticket",
      ticket,
      "--key-a",
      KEY_A,
      "--key-b",
      KEY_B,
      "--encoding",
      "utf8",
    ],
    content
  );
  if (result.held !== true) {
    throw new Error(`prove-write refused ${relPath}: ${JSON.stringify(result)}`);
  }
  return result;
}

function readRecord(relPath) {
  const result = runDoor(["read", "--path", `${RECORD_REL}/${relPath}`, "--ticket", TBS_WORKTREE]);
  if (result.held === true) return result.content;
  if (result.refusal === "read-failed" && /cannot find the file/i.test(result.detail || "")) return null;
  throw new Error(`door read refused ${relPath}: ${JSON.stringify(result)}`);
}

function parseJsonl(text) {
  if (!text) return [];
  const rows = [];
  for (const line of text.split("\n")) {
    if (!line.trim()) continue;
    rows.push(JSON.parse(line));
  }
  return rows;
}

function jsonlBytes(rows) {
  return rows.length ? rows.map((row) => JSON.stringify(row)).join("\n") + "\n" : "";
}

function runDebian(program, args) {
  const claim = `debian-run|${HOST}|${program} ${args.join(" ")}|${TBS_ROOT}`;
  const wrote = proveWrite(CLAIM_REL, claim, TBS_ROOT);
  if (wrote.held !== true) throw new Error("claim write refused");
  const claimPath = `${ROOT}/${CLAIM_REL}`;
  const signed = spawnSync(DOOR, ["envelope", "sign", claimPath, KEY_A, KEY_B], {
    cwd: ROOT,
    env: ENV,
    encoding: "utf8",
    maxBuffer: 8 * 1024 * 1024,
  });
  if (signed.status !== 0) {
    throw new Error(`envelope sign failed: ${(signed.stderr || signed.stdout || "").slice(0, 300)}`);
  }
  const proof = signed.stdout.trim();
  const doorArgs = ["debian-run", "--program", program];
  for (const arg of args) doorArgs.push("--arg", arg);
  doorArgs.push("--ticket", TBS_ROOT, "--proof", proof);
  const answer = runDoor(doorArgs);
  if (answer.held !== true) {
    throw new Error(`debian-run refused ${program}: ${JSON.stringify(answer)}`);
  }
  return answer.stdout ?? "";
}

function sqliteRows(db, sql) {
  const out = runDebian("/usr/bin/sqlite3", ["-readonly", "-json", db, sql]);
  if (!out.trim()) return [];
  const rows = JSON.parse(out);
  return Array.isArray(rows) ? rows : [];
}

function fileSnapshot(file) {
  const digestOut = runDebian("/usr/bin/b3sum", [file]).trim();
  const digest = digestOut.split(/\s+/)[0];
  const statOut = runDebian("/usr/bin/stat", ["-c", "%s %y", file]).trim();
  const firstSpace = statOut.indexOf(" ");
  return {
    path: file,
    blake3: `blake3:${digest}`,
    bytes: Number(statOut.slice(0, firstSpace)),
    modified: statOut.slice(firstSpace + 1),
  };
}

function main() {
  const started = Date.now();
  const now = new Date().toISOString();

  const liveSnapshot = fileSnapshot(LIVE_DB);
  const backupSnapshot = fileSnapshot(BACKUP_DB);

  const liveTurns = sqliteRows(LIVE_DB, TURNS_SQL);
  const backupTurns = sqliteRows(BACKUP_DB, TURNS_SQL);
  const collabRows = sqliteRows(LIVE_DB, COLLAB_SQL);

  // Merge rule: the live store wins for an id it holds. The newest pre-purge backup
  // supplies ids the live store discarded. Each chosen row keeps its source path.
  const merged = new Map();
  for (const row of backupTurns) {
    merged.set(row.id, { row, source: BACKUP_DB, snapshot: backupSnapshot });
  }
  for (const row of liveTurns) {
    merged.set(row.id, { row, source: LIVE_DB, snapshot: liveSnapshot });
  }
  const chosenTurns = [...merged.values()].sort((a, b) => {
    const byCreated = String(a.row.created_at || "").localeCompare(String(b.row.created_at || ""));
    if (byCreated !== 0) return byCreated;
    return String(a.row.id).localeCompare(String(b.row.id));
  });

  const existingTurnText = readRecord("turns.jsonl");
  const existingTurns = parseJsonl(existingTurnText);
  const existingTurnById = new Map();
  for (const line of existingTurns) {
    const key = `${line.source_row}|${line.source_path}`;
    if (!existingTurnById.has(key)) existingTurnById.set(key, []);
    existingTurnById.get(key).push(line);
  }

  const newTurns = [];
  for (const entry of chosenTurns) {
    const rowJson = JSON.stringify(entry.row);
    const prior = existingTurnById.get(`${entry.row.id}|${entry.source}`) || [];
    const same = prior.some((line) => JSON.stringify(line.row) === rowJson);
    if (same) continue;
    const rowDigest = hashBytes(rowJson);
    newTurns.push({
      schema: "marlowe-watch.turn/1",
      source: `debian:${HOST}:${entry.source}#turns`,
      source_path: entry.source,
      source_table: "turns",
      source_row: entry.row.id,
      attribution: "Marlowe, Basement Chat PWA civilian on Debian 192.168.0.15",
      fidelity: "verbatim",
      captured_at: now,
      time: {
        created_at: entry.row.created_at ?? null,
        updated_at: entry.row.updated_at ?? null,
      },
      row: entry.row,
      row_digest: rowDigest,
      source_snapshot: entry.snapshot,
    });
  }

  const allTurns = existingTurns.concat(newTurns);
  const turnsBytes = jsonlBytes(allTurns);
  let turnsWritten = null;
  if (newTurns.length > 0 || existingTurnText === null) {
    turnsWritten = proveWrite(`${RECORD_REL}/turns.jsonl`, turnsBytes, TBS_WORKTREE);
  }
  const turnsDigest = hashBytes(turnsBytes);

  const existingCollabText = readRecord("collab.jsonl");
  const existingCollab = parseJsonl(existingCollabText);
  const existingCollabByKey = new Map();
  for (const line of existingCollab) {
    const key = `${line.source_row}|${line.source_path}`;
    if (!existingCollabByKey.has(key)) existingCollabByKey.set(key, []);
    existingCollabByKey.get(key).push(line);
  }
  const newCollab = [];
  for (const row of collabRows) {
    const rowJson = JSON.stringify(row);
    const prior = existingCollabByKey.get(`${row.id}|${LIVE_DB}`) || [];
    const same = prior.some((line) => JSON.stringify(line.row) === rowJson);
    if (same) continue;
    newCollab.push({
      schema: "marlowe-watch.collab/1",
      source: `debian:${HOST}:${LIVE_DB}#collab`,
      source_path: LIVE_DB,
      source_table: "collab",
      source_row: row.id,
      attribution: "Marlowe, Basement Chat PWA civilian on Debian 192.168.0.15",
      fidelity: "verbatim",
      captured_at: now,
      time: { at: row.at ?? null },
      row,
      row_digest: hashBytes(rowJson),
      source_snapshot: liveSnapshot,
    });
  }
  const allCollab = existingCollab.concat(newCollab);
  const collabBytes = jsonlBytes(allCollab);
  if (newCollab.length > 0 || existingCollabText === null) {
    proveWrite(`${RECORD_REL}/collab.jsonl`, collabBytes, TBS_WORKTREE);
  }
  const collabDigest = hashBytes(collabBytes);

  const existingLogText = readRecord("pull-log.jsonl");
  const logRows = parseJsonl(existingLogText);
  const pullNumber = logRows.length + 1;
  const uniqueTurnIds = new Set(allTurns.map((line) => line.source_row));
  const logRow = {
    schema: "marlowe-watch.pull/1",
    pull: pullNumber,
    at: now,
    command: "node lives/ruan/marlowe-watch/probes/marlowe-watch/pull.mjs",
    source_db: {
      live: liveSnapshot,
      backup: backupSnapshot,
    },
    new_turns: newTurns.length,
    new_turn_rows: newTurns.map((line) => line.source_row),
    total_turn_lines: allTurns.length,
    total_unique_turn_ids: uniqueTurnIds.size,
    new_collab: newCollab.length,
    new_collab_rows: newCollab.map((line) => line.source_row),
    total_collab_lines: allCollab.length,
    record: {
      "turns.jsonl": turnsDigest,
      "collab.jsonl": collabDigest,
    },
  };
  logRows.push(logRow);
  proveWrite(`${RECORD_REL}/pull-log.jsonl`, jsonlBytes(logRows), TBS_WORKTREE);

  const state = {
    schema: "marlowe-watch.state/1",
    ticket: TICKET_ID,
    branch: "ruan/marlowe-watch",
    worktree: "lives/ruan/marlowe-watch",
    record_path: RECORD_REL,
    source_host: HOST,
    source_store: {
      live: LIVE_DB,
      backup: BACKUP_DB,
      table: "turns",
      merge_rule: "live row wins for an id in live; newest pre-purge backup supplies ids missing from live",
    },
    pull_count: pullNumber,
    last_pull_at: now,
    counts: {
      turn_lines: allTurns.length,
      unique_turn_ids: uniqueTurnIds.size,
      collab_lines: allCollab.length,
    },
    record_digests: {
      "turns.jsonl": turnsDigest,
      "collab.jsonl": collabDigest,
    },
    seen_turn_keys: allTurns.map((line) => `${line.source_row}|${line.row_digest}`),
    seen_collab_keys: allCollab.map((line) => `${line.source_row}|${line.row_digest}`),
    last_pull: logRow,
  };
  proveWrite(`${RECORD_REL}/state.json`, JSON.stringify(state, null, 2) + "\n", TBS_WORKTREE);

  console.log(
    JSON.stringify(
      {
        held: true,
        pull: pullNumber,
        at: now,
        new_turns: newTurns.length,
        new_turn_rows: newTurns.map((line) => line.source_row),
        total_turn_lines: allTurns.length,
        total_unique_turn_ids: uniqueTurnIds.size,
        new_collab: newCollab.length,
        new_collab_rows: newCollab.map((line) => line.source_row),
        total_collab_lines: allCollab.length,
        record_path: path.posix.join(ROOT, RECORD_REL).replace(ROOT, ""),
        record_path_windows: `${ROOT}/${RECORD_REL}`,
        turns_digest: turnsDigest,
        collab_digest: collabDigest,
        turns_written: turnsWritten !== null,
        live_db: liveSnapshot,
        backup_db: backupSnapshot,
        seconds: Number(((Date.now() - started) / 1000).toFixed(2)),
      },
      null,
      2
    )
  );
}

try {
  main();
} catch (error) {
  console.log(JSON.stringify({ held: false, error: String(error.message || error) }, null, 2));
  process.exit(1);
}
