// Turn publish entry point for the shared skydive tools.
// It forwards to the office client's turn-publish mode and keeps the project root as cwd.
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = [path.join(HERE, 'client.mjs'), 'turn-publish', ...process.argv.slice(2)];
const result = spawnSync(process.execPath, args, { stdio: 'inherit', env: process.env, windowsHide: true });
process.exit(result.status === null ? 1 : result.status);
