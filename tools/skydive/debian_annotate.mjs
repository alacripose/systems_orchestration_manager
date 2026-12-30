// Prepared wiring for the Debian-side surface. Marlowe and Oriel own that surface.
// The Windows surface does not import or call this module. When the Debian surface is
// ready to annotate a capture, it calls runDebianAnnotate with the capture paths, agent,
// cursor point, screen size and bubble text.
//
// Python selection: call python3 from PATH first. If that spawn fails or exits non-zero,
// retry with /usr/bin/python3. Reason: a non-login Debian shell or service can have a PATH
// without /usr/bin, while /usr/bin/python3 is the system interpreter path on Debian.
// No package is installed on the Debian machine; the helper uses only the standard library.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const DEBIAN_ANNOTATE_SCRIPT = path.join(HERE, 'annotate_capture_debian.py');
export const DEBIAN_PYTHON_FALLBACK = '/usr/bin/python3';

export function buildDebianAnnotateArgs({
    inputPath,
    outputPath,
    agent = '',
    x = 0,
    y = 0,
    screenWidth = 1024,
    screenHeight = 768,
    text = '',
} = {}) {
    return [
        DEBIAN_ANNOTATE_SCRIPT,
        '--input', inputPath,
        '--output', outputPath,
        '--agent', agent,
        '--x', String(x),
        '--y', String(y),
        '--screen-width', String(screenWidth),
        '--screen-height', String(screenHeight),
        '--text-b64', text ? Buffer.from(String(text), 'utf8').toString('base64') : '',
    ];
}

export function runDebianAnnotate(opts = {}, deps = {}) {
    const spawn = deps.spawnSync || spawnSync;
    const fsImpl = deps.fs || fs;
    if (!fsImpl.existsSync(DEBIAN_ANNOTATE_SCRIPT)) {
        return { ok: false, refusal: 'capture-annotate-missing', detail: `annotate script not found at ${DEBIAN_ANNOTATE_SCRIPT}` };
    }
    const args = buildDebianAnnotateArgs(opts);
    const attempts = [];
    let result = null;
    let used = '';
    for (const program of ['python3', DEBIAN_PYTHON_FALLBACK]) {
        const r = spawn(program, args, { encoding: 'utf8', timeout: 60000, windowsHide: true });
        attempts.push({
            program,
            status: r.status,
            error: r.error ? String(r.error.code || r.error.message) : null,
        });
        result = r;
        if (!r.error && r.status === 0 && fsImpl.existsSync(opts.outputPath)) {
            used = program;
            break;
        }
    }
    if (!used) {
        return {
            ok: false,
            refusal: 'capture-annotate-failed',
            attempts,
            detail: `could not draw the note with python3 or ${DEBIAN_PYTHON_FALLBACK}: ${String((result && (result.stderr || result.error || result.stdout)) || 'no output').slice(0, 240)}`,
        };
    }
    return {
        ok: true,
        program: used,
        attempts,
        stdout: String((result && result.stdout) || '').trim(),
    };
}
