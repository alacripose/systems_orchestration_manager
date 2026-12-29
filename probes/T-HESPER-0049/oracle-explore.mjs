// Discovery probe: run unmodified corpus.mjs in place with real resources on WSL Debian node.
const mod = await import("file:///mnt/c/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/src/corpus.mjs");
const { Corpus, corpus, PROJECT_ROOT } = mod;
const c = new Corpus();
const base = [...c.baseline.entries()].slice(0, 40);
const lexTop = [...c.lexicon.entries()].sort((a, b) => b[1] - a[1]).slice(0, 15);
const lexSize = c.lexicon.size;
const cues = [...c.cues.entries()].slice(0, 8);
const words = ["walk", "take", "craft", "go", "tree", "stone", "book", "hello", "world", "wood", "pick", "mine", "build", "explore", "gather", "place", "break", "look", "move", "say", "approach", "chop"];
const counts = {};
for (const w of words) counts[w] = c.count(w);
const prefers = {};
for (const w of words) prefers[w] = c.prefer([w, w.toUpperCase(), "zzzmissing"]);
const pairExamples = {};
for (const v of ["EXECUTE", "execute", "LOOK", "look", "take", "TAKE", "move", "say", "craft", "gather"]) pairExamples[v] = c.pair(v);
const out = {
  project_root: PROJECT_ROOT,
  lex_size: lexSize,
  lex_top: lexTop,
  baseline: base,
  baseline_size: c.baseline.size,
  cues_size: c.cues.size,
  cues_sample: cues,
  procedure: c.procedure(),
  counts,
  prefers,
  pairExamples,
  tokens: ["Hello, world 42 don't STOP", "", null, "a1b2 33 it's", "  MIXED_case-words  "].map(t => ({ in: t, out: c.tokens(t) })),
  salience: ["hello world", "", "nonexistentword", "take the stone", "42 99"].map(t => ({ in: t, out: c.salience(t) })),
  unattested: ["hello world", "take the stone", "qwertyuiop 42", "", "walk to the tree"].map(t => ({ in: t, out: c.unattested(t) })),
  classify: [
    "r1: TAKE [stone]",
    "  ref: LOOK [ the tree ]  ",
    "r1: take [stone]",
    "r1 TAKE [stone]",
    "r1: TAKE stone",
    "r1: UNKNOWNVERB [x]",
    ": TAKE [x]",
    "r 1: TAKE []",
    null,
    "r:1: TAKE [a]"
  ].map(l => ({ in: l, out: c.classify(l) })),
  compose: [
    ["r1", "TAKE", "stone"],
    ["r1", "take", "stone"],
    ["r1", "UNKNOWN", "stone"],
    ["", "TAKE", "stone"],
    ["r1", "TAKE", ""],
    ["r1", "TAKE", "a [b]"],
    ["r1", "TAKE", "  spaced  "],
    ["r:1", "TAKE", "stone"],
    ["r1", "LOOK", "the tree"]
  ].map(a => ({ in: a, out: c.compose(a[0], a[1], a[2]) }))
};
console.log(JSON.stringify(out, null, 1));
