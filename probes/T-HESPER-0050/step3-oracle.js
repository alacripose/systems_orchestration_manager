const fs = require('fs');
const cp = require('child_process');
const H = require('./door.js');

cp.execFileSync(process.execPath, [H.lane + '/gen-cases.js'], { stdio: 'inherit' });
const res = H.runScript(H.lane + '/oracle-wrap.py', 'oracle-cases-receipt', undefined, ['./oracle/driver.mjs', H.lane + '/cases.txt']);
const out = (res.stdout || '').replace(/\r\n/g, '\n');
fs.writeFileSync(H.lane + '/oracle-cases.out', out, 'utf8');
console.log('oracle exit', res.status, 'held', res.json ? res.json.held : '', res.json ? (res.json.refusal || '') : '');
if (res.stderr) console.log('stderr', res.stderr.slice(0, 2000));
console.log(out);
console.log('bytes', Buffer.byteLength(out), 'digest', H.hash(H.lane + '/oracle-cases.out'));
