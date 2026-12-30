const fs = require('fs');
const H = require('./door.js');

// 1. Breach row for the T-HESPER-0049 refused node socket listen path outside the lane
const code = 'hesper-breach-socket-path-outside-lane-t0049';
const instruction = "Record this single breach row for T-HESPER-0049: while opening the T-HESPER-0049 ticket, Hesper ran a node command that called net.createServer listen on a named pipe path. The harness node-loopback wrapper resolved that path under C:/Users/ala/.config and the listen failed with EACCES permission denied, so the pipe was never created and nothing was written. The act was an own-tool attempt to place a socket or pipe path outside the lane, under contract revision 1.2 clause 10 Prohibited bypasses (direct local filesystem access and bare shell or subprocess execution) and clause 53 classification, and the family rule that own tools touch only the current lane folder and no socket, pipe or file goes anywhere else, not even one the machine refuses. The ticket it belonged to is T-HESPER-0049. A refused act still belongs on the record. The repair wanted is ticket and lane first, then prove-write or signed door writes with claim files inside the lane, never a pipe or socket path anywhere, and the T-HESPER-0049 handback line that said no breach was wrong and is corrected here.";
const details = [
  "type=assumption; time=2026-12-26 at the start of T-HESPER-0049 while opening that ticket, exact clock time not recorded in a receipt beyond the failed command output; rests_on=T-HESPER-0049 ticket digest blake3:ccbc1b14bfbcb5555de60f4c17338f638c1758b455624909912ef25fbd14d6cc and Buffy ruling in the T-HESPER-0050 handback; line=The failed listen ran in that window, so the clock time is typed as an assumption.",
  "type=fact; time=2026-12-26, exact clock time not recorded, within the assumption window above; rests_on=the failed node command output shown in the T-HESPER-0049 session: Error listen EACCES permission denied at Server.setupListenHandle, stack through freebuff-desktop node-loopback.cjs listen, address text ending pipehesper-t49-2200; line=Hesper ran node net.createServer with a listen path built from backslash characters for a named pipe. The wrapper resolved it under C:/Users/ala/.config and the call failed with EACCES permission denied on the path shown as pipehesper-t49-2200, so no socket or pipe was created and no file was written.",
  "type=fact; time=2026-12-26, exact clock time not recorded, within the assumption window above; rests_on=T-HESPER-0049 lane and session record; line=The T-HESPER-0049 ticket was opened later in that turn with another method, and the T-HESPER-0049 handback wrongly said no own-tool breach happened in that turn.",
  "type=fact; time=2026-12-26; rests_on=contract revision 1.2 digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 clauses 10 and 53, the family rule that own tools touch only the current lane folder and no socket, pipe or file goes anywhere else, and Buffy answer in the T-HESPER-0050 handback; line=A listen or socket path outside the lane is an own-tool act outside the lane and outside the door even when the machine refuses it, so it is recorded as a breach row and not hidden.",
  "type=decision; time=2026-12-26; rests_on=Buffy ruling in the T-HESPER-0050 handback; line=Record one breach row through the door for the T-HESPER-0049 failed node unix-socket listen, say in the T-HESPER-0050 ticket that the row exists, and for T-HESPER-0050 and after use no socket or pipe anywhere, only claim files inside the lane and door prove-write or signed writes."
];
const j = H.recordRow('probes/T-HESPER-0050/breach-t0049-socket.jsonl', 'breach-record', code, instruction, details);
console.log('breach held', j.held, 'digest', j.digest, 'bytes', j.bytes, 'refusal', j.refusal || '');
fs.writeFileSync(H.lane + '/breach-record-copy.json', JSON.stringify(j, null, 2));

// 2. Reads under fresh T-HESPER-0050 ticket
H.doorRead('F:/Documents/civilians/contracts/development_contract.md', 'contract-read', 'civilians');
H.doorRead('C:/Users/ala/Documents/shploingus-clean/AGENT-language.md', 'agent-language-read', 'shploingus-clean');
H.doorRead(H.root + '/AGENTS.md', 'own-agents-read', 'systems_orchestration_manager');
H.doorRead(H.root + '/lives/hesper/tree/AGENTS.md', 'own-hesper-agents-read', 'systems_orchestration_manager');
H.doorRead('tickets/T-HESPER-0050.md', 'read-ticket-open', 'systems_orchestration_manager');
H.doorRead('C:/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/src/perception.mjs', 'read-perception', 'ala_civ_bots_prototype');
H.doorList('C:/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/src', 'list-residents-src', 'ala_civ_bots_prototype');
H.doorRead('C:/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/package.json', 'read-residents-package', 'ala_civ_bots_prototype');
H.doorRead('.', 'scope-list', 'systems_orchestration_manager');
const p = H.doorRead('C:/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/src/perception.mjs', 'read-perception-text', 'ala_civ_bots_prototype');
fs.writeFileSync(H.lane + '/reads/perception.mjs', p.content || '', 'utf8');
console.log('perception text bytes', Buffer.byteLength(p.content || ''), 'digest', H.hash(H.lane + '/reads/perception.mjs'));

// 3. Free space before any build (copy of T-HESPER-0049 after receipt)
const prev = H.doorRead('probes/T-HESPER-0049/free-space-after.json', 'read-t49-freespace-after', 'systems_orchestration_manager');
fs.writeFileSync(H.lane + '/free-space-before.json', JSON.stringify(prev, null, 2));
