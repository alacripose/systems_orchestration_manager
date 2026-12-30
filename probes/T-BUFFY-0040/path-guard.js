const fs = require('fs');
const path = require('path');

// Lane path guard for T-BUFFY-0040. Resolves the lane and each target to real paths.
const lane = fs.realpathSync('F:/Documents/systems_orchestration_manager/probes/T-BUFFY-0040');
const args = process.argv.slice(2);
if (args.length === 0) {
  console.log('REFUSE no path given: pass the lane path as an argument');
  process.exit(1);
}
let failed = false;
for (const arg of args) {
  let real;
  try {
    real = fs.realpathSync(path.resolve(arg));
  } catch (e) {
    console.log('REFUSE ' + arg + ': cannot resolve path');
    failed = true;
    continue;
  }
  const rel = path.relative(lane, real);
  const inside = rel === '' || (rel !== '..' && !rel.startsWith('..' + path.sep) && !path.isAbsolute(rel));
  if (inside) console.log('ALLOW ' + real + ' inside lane ' + lane);
  else { console.log('REFUSE ' + arg + ' -> ' + real + ': outside lane ' + lane); failed = true; }
}
process.exit(failed ? 1 : 0);
