const fs = require('fs');
const cp = require('child_process');
const H = require('./door60.js');
const lane = H.lane;
const T = H.T60('systems_orchestration_manager');
const ports = {
  axis: { ticket: '0042', mod: 'axis.mjs', acceptedSrc: 'blake3:7b3aabc9a8e5edde1616f6a5d40cbd640c46b13b455081ea7083749274c93250', acceptedCase: 'blake3:23d1eab236360f244aff774999df5dab956071d8805749383808f3f1ff3e5201', acceptedTicket: 'blake3:4fe98ce8de7168622007d1b975de37284f2cdb953183ac1b88b773acd976c633', acceptedTicketBytes: 25833, acceptedRows: 186 },
  verbs: { ticket: '0046', mod: 'verbs.mjs', acceptedSrc: 'blake3:0b6bbce358f302194e35921818e429e775328e84e29ed004881445af77e5c5e4', acceptedCase: 'blake3:5ae65ad8c2de0584fb0156e7be6ef21c808d6ebd73eeeb5b07395eb7de04b9b6', acceptedTicket: 'blake3:aa0274e50663bb22e29c6dd591d73c2e79cb031e3bb5e02bc01fe1f543f98b51', acceptedTicketBytes: 25827, acceptedRows: 95 },
  pathfinder: { ticket: '0047', mod: 'pathfinder.mjs', acceptedSrc: 'blake3:0c8257a50b4bfa09da2579a638613c5f6ff10d638295b0728ea213e17febbca2', acceptedCase: 'blake3:2926a790417cd6b156f9d7f26d2331ecba512786d1337c6f69e43a8b0fa1efa6', acceptedTicket: 'blake3:730805fcda1561bd288f72de14054573cd65a8f833b13c1633fa847be949996e', acceptedTicketBytes: 25156, acceptedRows: 41 },
  recipes: { ticket: '0048', mod: 'recipes.mjs', acceptedSrc: 'blake3:13c4d8429dd6d538a342cf84f318db0ef77d0061de7d20e008d64f3a35850653', acceptedCase: 'blake3:4760ab0f92ba258786e3d7e4d3f545527a05ca1cb68577f594c9f92825496749', acceptedTicket: 'blake3:c10b6c3d72715f9c1f0e9ddbf019f772a026f558755a2914cfdbf7950970e15e', acceptedTicketBytes: 32063, acceptedRows: 68 },
  corpus: { ticket: '0049', mod: 'corpus.mjs', acceptedSrc: 'blake3:b4e87a1c124ff24bc396522f31593230f6cf51f3f3a26feef7245f46bc330e47', acceptedCase: 'blake3:cb936340eb970a9d5693502c871db95bc4a8ebea114afa1b11d263eb0fe56256', acceptedTicket: 'blake3:99c171a05e47e349e0c5891b4a40a3750e91dd0397dc26d2dfd20c7485ee7d9b', acceptedTicketBytes: 32864, acceptedRows: 133 },
  perception: { ticket: '0050', mod: 'perception.mjs', acceptedSrc: 'blake3:e5c73ccc8a2958a98ccff55533b30fb7f228ae4e8852d25e9819fe1a382d0d18', acceptedCase: 'blake3:28d2dbcc8715164afe5ddc284e838fce541365355f24b17d9ad79cba6a102fa8', acceptedTicket: 'blake3:eb141e7e249a2ee160e9a7a139f32177df9be95950b004a82529c57a239152dd', acceptedTicketBytes: 52506, acceptedRows: 20 },
  store: { ticket: '0051', mod: 'store.mjs', acceptedSrc: 'blake3:0a7eea6ef2fe43e06230dbbdb0df710a41476bb9c3f8d3d68f2ad2b897db7ee0', acceptedCase: 'blake3:07f9cc18afa5da5393d284ce5a534c61fe5b9534ad72890b6681de92c55e6321', acceptedTicket: 'blake3:9e11b5d660f1d97fa1dd296b28769acf18ffc8c4f110596426e36b678ae5938a', acceptedTicketBytes: 42922, acceptedRows: 21 },
  observation: { ticket: '0052', mod: 'observation.mjs', acceptedSrc: 'blake3:98fa99adfc6793f9c353550f0fd97c6dcfe4706a25ac847244cb5b3168ed44cb', acceptedCase: 'blake3:7b8d9c3a3ffe44dd2374f85cde31e1f73d888bed895e86104a9e6c658a701e26', acceptedTicket: 'blake3:e567a0e29fe50b889e1d9cb9dcdbe9b029784a15ff8bfd4ab572c97e81aa9770', acceptedTicketBytes: 17596, acceptedRows: 16 },
  frame: { ticket: '0055', mod: 'frame.mjs', acceptedSrc: 'blake3:1bd307cb2dac375e6ab09960e7d69cc59df8de063774981cde43a64a49d84be7', acceptedCase: 'blake3:499e9dfbac3c8564ac2cc57e73c853dabc1532f46f52dc63052d62f2213194e2', acceptedTicket: 'blake3:fde3c07e8e174a48a771cbfd22109213465be67bc2cf6211da1daa608133284e', acceptedTicketBytes: 15021, acceptedRows: 70 }
};
const cmp = JSON.parse(fs.readFileSync(lane + '/compare-summary.json', 'utf8'));
const mt = f => fs.statSync(lane + '/' + f).mtime.toISOString();
const log = { ticket: 'T-HESPER-0060', generated_utc: new Date().toISOString(), ports: {} };
for (const [n, p] of Object.entries(ports)) {
  const tr = JSON.parse(fs.readFileSync(lane + '/ticket-' + p.ticket + '.json', 'utf8'));
  const src = JSON.parse(fs.readFileSync(lane + '/src-' + n + '-now.json', 'utf8'));
  const cs = JSON.parse(fs.readFileSync(lane + '/data-' + n + '-cases_' + (n === 'observation' || n === 'frame' ? 'json' : 'txt') + '.json', 'utf8'));
  const bin = JSON.parse(fs.readFileSync(lane + '/bin-' + n + '.json', 'utf8'));
  const c = cmp.ports[n];
  log.ports[n] = {
    ticket: { id: 'T-HESPER-' + p.ticket, digest: tr.digest, bytes: tr.bytes, read_time_utc: mt('ticket-' + p.ticket + '.json'), accepted_digest_in_record: p.acceptedTicket, accepted_bytes: p.acceptedTicketBytes },
    source: { path: 'ala_civ_bots_prototype/tools/residents/src/' + p.mod, accepted_digest: p.acceptedSrc, current_digest: src.digest, bytes: src.bytes, read_time_utc: mt('src-' + n + '-now.json'), moved: src.digest !== p.acceptedSrc },
    case_set: { accepted_digest: p.acceptedCase, current_digest: cs.digest, bytes: cs.bytes, read_time_utc: mt('data-' + n + '-cases_' + (n === 'observation' || n === 'frame' ? 'json' : 'txt') + '.json'), row_count_accepted: p.acceptedRows },
    binary: { path: 'lives/hesper/build/' + (n === 'axis' ? 'hesper-axis-gate.exe' : 'hesper-' + n + '.exe'), door_read_held: bin.held, door_read_refusal: bin.refusal || null, digest: bin.digest, bytes: bin.bytes, read_time_utc: mt('bin-' + n + '.json') },
    run: { exit: c.run.exit, held: c.run.held, state: c.run.state, refusal: c.run.refusal, run_time_utc: mt('run-' + n + '.json'), accepted_rows: p.acceptedRows, compare: c.compare, full_equal: c.full_stdout_vs_accepted_oracle_run !== undefined ? c.full_stdout_vs_accepted_oracle_run : (c.byte_equal_accepted_oracle !== undefined ? c.byte_equal_accepted_oracle : c.byte_equal_accepted_port_output) },
    classification: c.compare.diffs.length === 0 ? 'still matching' : 'port regression'
  };
}
fs.writeFileSync(lane + '/read-log.json', JSON.stringify(log, null, 2));
console.log('read-log written', Object.keys(log.ports).length);
// free space close + check-ins
H.runScript(lane + '/free-space60.py', 'free-space-60-close', 'systems_orchestration_manager');
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0060: regression sweep ran all nine accepted Blood binaries on their accepted case sets without rebuild. All nine row sets still match accepted rows; sources unchanged; no port regression. Recording table, tracker pathfinder note and commit next. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin-' + name);
}
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0060: sweep results recorded, gate and push next; no rebuild, no fix, no live kiroku change. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin2-' + name);
}
