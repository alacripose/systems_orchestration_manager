import path from 'node:path';
const lane = path.resolve('probes/T-BUFFY-0041');
const args = process.argv.slice(2);
if (args.length === 0) {
  console.log('ALLOW ' + lane);
  process.exit(0);
}
for (const a of args) {
  const p = path.resolve(a);
  if (p !== lane && !p.startsWith(lane + path.sep)) {
    console.log('REFUSE ' + p + ' outside lane ' + lane);
    process.exit(1);
  }
  console.log('ALLOW ' + p + ' inside lane ' + lane);
}
