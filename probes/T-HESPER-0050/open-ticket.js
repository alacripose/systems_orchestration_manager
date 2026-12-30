const fs = require('fs');
const H = require('./door.js');

// Write the opening ticket body to tickets/T-HESPER-0050.md through the door with a signed claim.
const bodyPath = H.lane + '/open-body.md';
const body = fs.readFileSync(bodyPath, 'utf8');
const dg = H.hash(bodyPath);
const T = H.T50('systems_orchestration_manager');
const dest = H.root + '/tickets/T-HESPER-0050.md';
const claim = 'write|' + H.win(dest) + '|' + dg + '|' + T;
fs.writeFileSync(H.lane + '/claim-open-ticket.txt', claim);
const proof = H.sign(H.lane + '/claim-open-ticket.txt');
// The door ticket route opens a ticket and records its digest; it overwrites the 6 byte probe body.
const res = H.runDoor(['ticket', '--write', 'tickets/T-HESPER-0050.md', '--ticket', T, '--proof', proof], Buffer.from(body, 'utf8'));
const j = H.save(res, 'ticket-open-receipt');
console.log('open held', j.held, 'bytes', j.bytes, 'digest', j.digest, j.refusal || '', (j.detail || '').slice(0, 300));
if (!j.held) process.exit(1);
fs.writeFileSync(H.lane + '/ticket-open-digest.txt', j.digest + '\n');
