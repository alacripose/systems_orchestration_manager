const fs = require('fs');
const H = require('./door56.js');
H.doorRead('probes/T-HESPER-0055/cases.json', 'read-t56-cases55', 'systems_orchestration_manager');
H.doorRead('probes/T-HESPER-0055/oracle/driver.mjs', 'read-t56-oracle-driver', 'systems_orchestration_manager');
H.doorRead('probes/T-HESPER-0055/read-frame-mjs.json', 'read-t56-frame-receipt', 'systems_orchestration_manager');
H.doorRead('probes/T-HESPER-0055/read-corpus-mjs.json', 'read-t56-corpus-receipt2', 'systems_orchestration_manager');
fs.writeFileSync(H.lane + '/empty.bin', '');
const r = H.runDoor(['hash', H.lane + '/empty.bin']);
H.save(r, 'hash-empty');
