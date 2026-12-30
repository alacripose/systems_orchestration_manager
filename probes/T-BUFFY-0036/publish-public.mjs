// Publishes the prose-gated route README and client to alacripose/orchestration-devkit main.
import { readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';

const repo = 'alacripose/orchestration-devkit';
const branch = 'main';
const files = [
  ['route/README.md', 'route/README.md', 'route: document signed lane write and refusals'],
  ['route/buffy-read.mjs', 'route/client/buffy-read.mjs', 'route: add signed lane write to Buffy client'],
];
const results = [];
for (const [remotePath, localPath, message] of files) {
  const shaRun = spawnSync('gh', ['api', `repos/${repo}/contents/${remotePath}`, '--jq', '.sha'], { encoding: 'utf8' });
  if (shaRun.status !== 0) {
    results.push({ remotePath, ok: false, stage: 'sha', stderr: String(shaRun.stderr).slice(0, 300) });
    continue;
  }
  const sha = shaRun.stdout.trim();
  const content = readFileSync(localPath).toString('base64');
  const payloadPath = 'probes/T-BUFFY-0036/public-payload.json';
  writeFileSync(payloadPath, JSON.stringify({ message, content, sha, branch }));
  const put = spawnSync('gh', ['api', '--method', 'PUT', `repos/${repo}/contents/${remotePath}`, '--input', payloadPath], { encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 });
  let commit = null;
  try { commit = JSON.parse(put.stdout).commit?.sha || null; } catch {}
  results.push({ remotePath, localPath, ok: put.status === 0, sha_before: sha, commit, stderr: String(put.stderr || '').slice(0, 300) });
}
writeFileSync('probes/T-BUFFY-0036/public-publish-result.json', JSON.stringify(results, null, 2) + '\n');
console.log(JSON.stringify(results, null, 2));
