const H = require('./door60.js');
const tickets = ['0041','0042','0043','0044','0045','0046','0047','0048','0049','0050','0051','0052','0055'];
for (const n of tickets) {
  H.doorRead('lives/hesper/tree/tickets/T-HESPER-' + n + '.md', 'ticket-' + n, 'systems_orchestration_manager');
}
const srcs = ['axis','corpus','frame','observation','pathfinder','perception','recipes','store','verbs'];
for (const s of srcs) {
  H.doorRead('C:/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/src/' + s + '.mjs', 'src-' + s + '-now', 'ala_civ_bots_prototype');
}
