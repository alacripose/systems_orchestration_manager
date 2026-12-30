const H = require('./door63.js');
const fs = require('fs');
H.doorList(H.root + '/probes/T-HESPER-0061', 't61-lane-list63', 'systems_orchestration_manager');
H.doorList(H.root + '/lives/hesper/tools/kiroku/data-test', 'data-test-list63', 'systems_orchestration_manager');
H.doorRead(H.root + '/lives/hesper/tools/kiroku/data-test/config.toml', 'data-test-config63', 'systems_orchestration_manager');
