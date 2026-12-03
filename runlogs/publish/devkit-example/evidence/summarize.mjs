// Unwrap the MCP stdio transcript into one row per response.
// A tool result is a JSON string inside result.content[0].text, so the raw line
// digest and the unwrapped payload digest are both evidence and both are kept.
import fs from 'node:fs';
import crypto from 'node:crypto';

const dir = 'evidence';
const inName = process.argv[2] ?? 'mcp-transcript.jsonl';
const outName = process.argv[3] ?? 'mcp-summary.json';
const read = (name) => fs.readFileSync(`${dir}/${name}`, 'utf8');
const sha = (text) => 'sha256:' + crypto.createHash('sha256').update(text).digest('hex');

const requests = read('mcp-requests.jsonl')
  .trim()
  .split(/\r?\n/)
  .map((line) => JSON.parse(line));
const byId = new Map(requests.filter((r) => r.id !== undefined).map((r) => [r.id, r]));

const strayLines = [];
const responses = read(inName)
  .trim()
  .split(/\r?\n/)
  .filter((line) => {
    if (line.startsWith('{')) return true;
    strayLines.push(line);
    return false;
  })
  .map((line) => {
    const message = JSON.parse(line);
    const request = byId.get(message.id);
    const text = message.result?.content?.[0]?.text;
    let body = null;
    if (typeof text === 'string') {
      try {
        body = JSON.parse(text);
      } catch {
        body = text;
      }
    }
    const method = request?.method ?? null;
    const tool = method === 'tools/call' ? request.params.name : method;
    return {
      id: message.id,
      tool,
      line_bytes: Buffer.byteLength(line),
      line_sha256: sha(line),
      payload_sha256: typeof text === 'string' ? sha(text) : null,
      held: body && typeof body === 'object' ? body.held ?? null : null,
      refusal: body && typeof body === 'object' ? body.refusal ?? null : null,
      evidence_digest: body && typeof body === 'object' ? body.evidence_digest ?? null : null,
      detail: body && typeof body === 'object' ? body.detail ?? null : null,
      keys: body && typeof body === 'object' && !Array.isArray(body) ? Object.keys(body) : null,
      devkit_modules: Array.isArray(body?.devkit_modules) ? body.devkit_modules.length : undefined,
      devkit_module_count: body?.devkit_module_count ?? null,
      total: body?.total ?? null,
      refused_count: typeof body?.refused === 'number' ? body.refused : null,
      held_count: typeof body?.held === 'number' ? body.held : null,
      refused_rows: Array.isArray(body?.rows)
        ? body.rows.filter((r) => r.state && r.state !== 'held').map((r) => ({ check: r.check, state: r.state, detail: r.detail }))
        : null,
      roles: Array.isArray(body?.roles) ? body.roles.length : undefined,
      components: Array.isArray(body?.components) ? body.components.length : undefined,
      missing_in_devkit: Array.isArray(body?.absent_in_devkit) ? body.absent_in_devkit.length : undefined,
      largest_gap: body?.the_largest_gap ?? null,
      tools: Array.isArray(message.result?.tools) ? message.result.tools.map((t) => t.name) : undefined,
      text_head: typeof body === 'string' ? body.slice(0, 160) : undefined,
    };
  });

const summary = {
  schema: 'devkit.mcp-summary/1',
  generated_at: new Date().toISOString(),
  requests: requests.length,
  responses: responses.length,
  stray_stdout_lines: strayLines,
  tools_listed: responses.find((r) => r.tools)?.tools ?? null,
  rows: responses,
};
fs.writeFileSync(`${dir}/${outName}`, JSON.stringify(summary, null, 2) + '\n');
console.log(JSON.stringify(summary, null, 1));
