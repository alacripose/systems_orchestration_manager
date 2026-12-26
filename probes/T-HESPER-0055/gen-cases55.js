const fs = require('fs');
const cp = require('child_process');
const H = require('./door55.js');
const lane = H.lane;
const R = n => JSON.parse(fs.readFileSync(lane + '/read-' + n + '.json', 'utf8')).content;

// Build unmodified module trees for oracle: real, fixture and empty-cues.
const frameText = R('frame-mjs');
const corpusText = R('corpus-mjs');
function putModule(root, resources) {
  fs.rmSync(root, { recursive: true, force: true });
  fs.mkdirSync(root + '/tools/residents/src', { recursive: true });
  fs.mkdirSync(root + '/src/main/resources/ensouled', { recursive: true });
  fs.writeFileSync(root + '/tools/residents/src/frame.mjs', frameText);
  fs.writeFileSync(root + '/tools/residents/src/corpus.mjs', corpusText);
  for (const [n, txt] of Object.entries(resources)) {
    fs.writeFileSync(root + '/src/main/resources/ensouled/' + n, txt);
  }
}
putModule(lane + '/oracle-sandbox', { 'prose_lexicon.tsv': R('prose_lexicon'), 'prose_baseline.tsv': R('prose_baseline'), 'prose_cues.tsv': R('prose_cues') });
const fixtureLex = [
  '# fixture lexicon for frame edge rows',
  'execute\t100', 'record\t50', 'frame\t7', 'wisdom\t9', 'alpha\t3', 'top\t4', 'solo\t5', 'dup\t6', ''
].join('\n');
const fixtureBase = '# fixture baseline\nEXECUTE\tProcedure\tDO\t14\n';
const fixtureCues = [
  '# fixture cues',
  'A\talpha\t20', 'A\tbeta\t10',
  'B\tgamma\t20', 'B\tdelta\t9',
  'TOP\ttop\t20', 'TOP\thigh\t10', 'RIVAL\trival\t10', 'RIVAL\tnear\t9',
  'DUP\tdup\t20', 'LONELY\tsolo\t20', 'LOW\ttiny\t1', 'LOW\tsmall\t2',
  'TIE_X\ttieone\t20', 'TIE_X\ttietwo\t20', 'TIE_Y\ttiea\t20', 'TIE_Y\ttieb\t20', ''
].join('\n');
putModule(lane + '/oracle-fixture', { 'prose_lexicon.tsv': fixtureLex, 'prose_baseline.tsv': fixtureBase, 'prose_cues.tsv': fixtureCues });
putModule(lane + '/oracle-empty', { 'prose_lexicon.tsv': '# empty fixture lexicon\nwisdom\t1\n', 'prose_baseline.tsv': fixtureBase, 'prose_cues.tsv': '# no cues\n' });

// Port resources base: same real and fixture files, readable by Blood port.
const pb = lane + '/resources';
fs.rmSync(pb, { recursive: true, force: true });
fs.mkdirSync(pb + '/real', { recursive: true });
fs.mkdirSync(pb + '/fixture', { recursive: true });
fs.mkdirSync(pb + '/empty', { recursive: true });
fs.writeFileSync(pb + '/real/prose_lexicon.tsv', R('prose_lexicon'));
fs.writeFileSync(pb + '/real/prose_baseline.tsv', R('prose_baseline'));
fs.writeFileSync(pb + '/real/prose_cues.tsv', R('prose_cues'));
fs.writeFileSync(pb + '/fixture/prose_lexicon.tsv', fixtureLex);
fs.writeFileSync(pb + '/fixture/prose_baseline.tsv', fixtureBase);
fs.writeFileSync(pb + '/fixture/prose_cues.tsv', fixtureCues);
fs.writeFileSync(pb + '/empty/prose_lexicon.tsv', '# empty fixture lexicon\nwisdom\t1\n');
fs.writeFileSync(pb + '/empty/prose_baseline.tsv', fixtureBase);
fs.writeFileSync(pb + '/empty/prose_cues.tsv', '# no cues\n');

const cases = [];
let rn = 0, fn = 0;
function add(kind, lib, op, extra) { const id = kind === 'R' ? 'r' + String(++rn).padStart(2, '0') : 'f' + String(++fn).padStart(2, '0'); cases.push(Object.assign({ id, kind, lib, op }, extra)); }
function parseR(utterance, extra) { add('R', 'real', 'parse', Object.assign({ tick: 12, source: 'chat', actor: 'hesper', index: 0, utterance }, extra || {})); }
function parseF(lib, utterance, extra) { add('F', lib, 'parse', Object.assign({ tick: 1, source: 'chat', actor: 'hesper', index: 1, utterance }, extra || {})); }

parseR('you must execute 2 tasks');
parseR('please record 3 facts for me');
parseR('you execute must never');
parseR('we go not shall');
parseR('must go not');
parseR('is are');
parseR('wisdom');
parseR('qzxqzx');
parseR('execute 2 3 tasks');
parseR('to him');
parseR('give him');
parseR('can you go');
parseR('hello me');
parseR('you go');
parseR('they give the book to her and run');
parseR('read a, b');
parseR("i'm reading");
parseR("don't stop 12");
parseR('123');
parseR('must can go');
parseR('can must go');
parseR('you not go');
parseR('you must not go');
parseR('the a an my your his her their our some any this that these those each every more go');
parseR('to for with from of in on at by into out about go');
parseR('he she we they it him them us go');
parseR('if when whenever while whilst because though although unless since whereas that go');
parseR('someone somebody something anyone anybody anything everyone everybody everything nobody nothing go');
parseR('yes no not go');
parseR('they run and go');
parseR('execute task task');
parseR('execute 0 tasks');
parseR('record a fact', { index: undefined });
add('R', 'real', 'shapeBasis', { utterance: 'wisdom wisdom again', shape: 'UPHOLD' });
add('R', 'real', 'shapeBasis', { utterance: 'nothing here', shape: 'UPHOLD' });
add('R', 'real', 'shapeBasis', { utterance: 'wisdom', shape: 'NOPE' });
add('R', 'real', 'shapeBasis', { utterance: 'wisdom', shape: '' });
add('R', 'real', 'verbBasis', { verb: 'execute' });
add('R', 'real', 'verbBasis', { verb: 'wisdom' });
add('R', 'real', 'verbBasis', { verb: 'qzxqzx' });
add('R', 'real', 'verbBasis', { verb: '' });
add('R', 'real', 'describe', { frame: { actor: 'hesper', verb: 'execute', objectKind: 'task', objectCount: 2, recipient: 'you', verbState: 'attested', claimShape: 'REQUIRE' } });
add('R', 'real', 'describe', { frame: { actor: '', verb: '', objectKind: '', objectCount: null, recipient: '', verbState: 'unknown', claimShape: '' } });
add('R', 'real', 'describe', { frame: { actor: 'hesper', verb: 'go', objectKind: '', objectCount: 0, recipient: '', verbState: 'named', claimShape: '' } });
add('R', 'real', 'describe', { frame: { actor: 'hesper', verb: 'go', verbState: 'named' } });

parseF('fixture', 'alpha beta');
parseF('fixture', 'top high rival near');
parseF('fixture', 'alpha beta gamma delta');
parseF('fixture', 'solo');
parseF('fixture', 'tiny small');
parseF('fixture', 'tieone tietwo tiea tieb');
parseF('fixture', 'dup dup');
parseF('fixture', 'execute alpha beta');
parseF('fixture', 'frame');
parseF('fixture', 'qzxqzx');
parseF('empty', 'dup dup');
add('F', 'empty', 'shapeBasis', { utterance: 'dup dup', shape: 'DUP' });
add('F', 'fixture', 'shapeBasis', { utterance: 'dup dup', shape: 'DUP' });
add('F', 'fixture', 'shapeBasis', { utterance: 'alpha beta', shape: 'A' });
add('F', 'fixture', 'verbBasis', { verb: 'alpha' });
add('F', 'fixture', 'verbBasis', { verb: 'frame' });
add('F', 'fixture', 'parse', { tick: 2, source: 'chat', actor: 'hesper', index: 0, utterance: null });
add('F', 'fixture', 'parse', { omitArgs: true });
add('F', 'fixture', 'parse', { tick: 4294967295, source: 'chat', actor: 'hesper', index: 4294967295, utterance: '' });
add('F', 'fixture', 'parse', { tick: 0, source: 'reset', actor: 'hesper', index: 5, utterance: 'execute' });
add('F', 'fixture', 'parse', { tick: -1, source: 'chat', actor: 'hesper', index: -2, utterance: '' });
parseF('fixture', 'dup dup', { tick: 3, source: '', actor: '', index: 4 });
parseF('fixture', '');
parseF('real', 'execute 002 tasks');
parseF('fixture', 'alpha beta', { tick: 0, source: 'reset', actor: 'hesper', index: 0 });
// remove undefined property so driver treats index as absent
for (const c of cases) if (c.index === undefined) delete c.index;
fs.writeFileSync(lane + '/cases.json', JSON.stringify(cases, null, 2));
console.log('cases', cases.length, 'R', rn, 'F', fn, 'frame', H.hash(lane + '/oracle-sandbox/tools/residents/src/frame.mjs'), 'corpus', H.hash(lane + '/oracle-sandbox/tools/residents/src/corpus.mjs'));
