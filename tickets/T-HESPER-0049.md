# T-HESPER-0049 - next Blood slice: ala_civ_bots_prototype tools/residents/src/corpus.mjs

Status: final. Opened 2026-12-26 by Hesper (she and her). Project: systems_orchestration_manager. Branch: life/hesper.

Agents register read before the act: agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager. Contract read digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 revision 1.2, suffix @civilians. Language file read digest blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a. Own AGENTS read digest blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296, read at both AGENTS.md and lives/hesper/tree/AGENTS.md, same digest.

Ordering rule: open T-HESPER-0049 through the door first. Make the lane folder probes/T-HESPER-0049/ second. Then every read, write, script and run goes through the door. Own tools touch only probes/T-HESPER-0049/.

## Chosen module and why it is next

Chosen: ala_civ_bots_prototype tools/residents/src/corpus.mjs, 4273 bytes, digest blake3:b4e87a1c124ff24bc396522f31593230f6cf51f3f3a26feef7245f46bc330e47. It is next on the fixed list order Buffy gave: say.mjs stays in the list marked blocked, recipes.mjs was accepted in T-HESPER-0048, and corpus.mjs is the next module on that order. The module has own logic in export class Corpus, no npm package import, and runs in isolation: its constructor takes a directory argument that defaults to the project resources and reads prose_lexicon.tsv, prose_baseline.tsv and prose_cues.tsv. The real resources are present in the project at src/main/resources/ensouled and were read through the door. No file in ala_civ_bots_prototype was written.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0049, systems_orchestration_manager. |
| 2. Owner instruction | Buffy brief of 2026-12-26 for T-HESPER-0049, corpus.mjs next. Same proof shape as recipes: old module unmodified on the carrier, Blood port, same cases both, every row compared, one row broken on purpose, real build and run output pasted. Real rows and edge rows counted apart. Cover every refusal and failure branch. If it needs a live game session or wraps an outside package, record blocked with the exact refusal and move on. Free space is thin, keep the build small and report the cost. Also amend T-0047 title line to carry blocked and keep root and tree-ticket receipts under separate names in the mirror. |
| 3. Governing clause | contract revision 1.2 blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 clauses 10, 11, 16, 17, 18, 20, 42, 53 and 54. |
| 4. Exact objective | read contract, language file, own AGENTS, corpus.mjs and its resources through the door, run unmodified corpus.mjs on the carrier with real resources and crafted fixtures including four refusal branches, port the Corpus slice in Blood under lives/hesper/tree/blood/corpus/, build with the family small profile, compare old and Blood output bytes on the same cases, break one row on purpose, amend the T-0047 title, record physical Debian refusal as the result, run prose writer and pinned gate, commit as Hesper <hesper@family> on life/hesper, push, never merge. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`; `probes/T-HESPER-0049/` for own files; `lives/hesper/tree` for branch mirror, ticket and Blood port; `lives/hesper/tree/blood/corpus/`; `lives/hesper/tree/probes/T-HESPER-0049/`; read-only on `C:/Users/ala/Documents/ala_civ_bots_prototype` through the door. |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `envelope`, `ticket`, `commit`, `push`, `scope`, `script`, `run`, `debian-read`, `debian-run`, `debian-write`, `environ`, `lifestream`; family prose writer and pinned gate under lives/sable/build; Blood compiler door run as before. |
| 7. Source material | contract revision 1.2 digest above; language file C:/Users/ala/Documents/shploingus-clean/AGENT-language.md; own AGENTS.md digest above; ala_civ_bots_prototype tools/residents/src/corpus.mjs and src/main/resources/ensouled prose_lexicon.tsv, prose_baseline.tsv, prose_cues.tsv; fixed list digest blake3:94cc404150a1e098501e5ae8ef4b40abee00b12e4cd3a9b9ab3a485640ac0d96, row count 12. |
| 8. Dependencies | office door, family prose writers and pinned gate, Blood compiler and Clang 21.1.8, WSL Debian carrier with node and python, physical Debian host known down and recorded again each time, lifestream 192.168.0.2:8842 known down. |
| 9. Expected changes | probes/T-HESPER-0049/ lane evidence; lives/hesper/tree/blood/corpus/main.blood and package.blood; lives/hesper/build/hesper-corpus.exe; lives/hesper/tree/probes/T-HESPER-0049/ mirror with one claim and proof pair per carried read; lives/hesper/tree/tickets/T-HESPER-0049.md; T-0047 title amendment in ticket and tree copies; tracker section in lives/hesper/tree/tickets/T-HESPER-0008.md; authority row in logs/authority/2026-12-26-hesper-corpus-slice.jsonl. |
| 10. Acceptance criteria | ticket opened first with all 17 clause 17 items and backticked row 5 root; old and Blood output bytes compared on same cases with real and edge rows counted apart; every failure branch covered; one deliberate break named with row, expected and got text; missing Debian host route recorded as result; writer and gate receipts recorded; check-in refusals kept with no delivery claim; T-0047 title carries blocked; commit and push as Hesper hesper@family, never merge. |
| 11. Tests and probes | door reads and list, door script carrier oracle on WSL Debian node, door run, door debian-read and debian-run attempts, family prose writer, pinned gate, check-ins, commit and push. |
| 12. Evidence requirements | digests of contract, language file, AGENTS, module, resources, oracle outputs, Blood source and binary; build and run receipts; comparison receipt; Debian refusal receipts; gate receipt with digest and pin; commit and push receipts and final pushed head; mirror list. |
| 13. External side effects | life/hesper branch commit and push only. |
| 14. Required human approvals | none. |
| 15. Delegation permissions | none. |
| 16. Known risks | issue 167 gate findings trip on quoted paths, code spans and table cells outside the clause 17 table; record refusal counts as the result. Physical Debian host known down and recorded each time. Free space thin. corpus.mjs reads three TSV files from disk; missing files and a baseline without EXECUTE throw exact messages, covered as cases. |
| 17. Completion and refusal conditions | complete when ticket, title amendment, port, build, run comparison, ticket sections, gate receipt, mirror with pairs, check-ins, commit and push are at pushed head. Refuse writes outside the door, temp paths, writes to ala_civ_bots_prototype, stand-ins for Debian routes, and any claim not seen in output. |

## First acts and own-tool breach

Ticket T-HESPER-0049 was opened through the door first at digest blake3:ccbc1b14bfbcb5555de60f4c17338f638c1758b455624909912ef25fbd14d6cc, 5733 bytes, read back receipt read-ticket-open.json. Lane folder probes/T-HESPER-0049/ was made second. No own-tool breach happened in this turn: all commands after the lane existed used the door read, list, script, run and write routes and wrote only inside probes/T-HESPER-0049/.

## T-HESPER-0047 title amendment

Under this ticket the T-HESPER-0047 title line was amended to carry the word blocked as well as the status line, through signed door writes with if-digest, in tickets/T-HESPER-0047.md, lives/hesper/tree/tickets/T-HESPER-0047.md and lives/hesper/tree/probes/T-HESPER-0047/ticket-final-body.md. Title before: T-HESPER-0047 - next Blood slice: ala_civ_bots_prototype tools/residents/src/pathfinder.mjs. Title after adds: blocked on a missing Blood package route (wrapper contract only). All three copies changed from digest blake3:d7bbd11d2bf57554c9e06854a49842fd9ace6935907565bdd709f4a04b67d72e to digest blake3:730805fcda1561bd288f72de14054573cd65a8f833b13c1633fa847be949996e, 25,156 bytes, read back the same digest in all three. The write and readback receipts are kept under separate names for the root ticket, the tree ticket and the tree probe copy: amend-title-write-root-ticket.json, amend-title-readback-root-ticket.json, amend-title-write-tree-ticket.json, amend-title-readback-tree-ticket.json, amend-title-write-tree-probe-ticket.json, amend-title-readback-tree-probe-ticket.json. No other line of T-HESPER-0047 was changed and the gate result 172/86 stays as recorded.

## Registers and inputs read through the door

Contract read receipt contract-read.json digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81, 85,367 bytes, suffix @civilians. Language file read receipt agent-language-read.json digest blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a, 2,952 bytes, suffix @shploingus-clean. Own AGENTS read receipts own-agents-read.json and own-hesper-agents-read.json digest blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296, 56,377 bytes each. Fixed list read receipt list-residents-src.json digest blake3:94cc404150a1e098501e5ae8ef4b40abee00b12e4cd3a9b9ab3a485640ac0d96, 12 rows, suffix @ala_civ_bots_prototype. Residents package.json read digest blake3:e4b9a0dc86a4b1f25a5d56b8edc9135dc2690095154b28b55ec61a090edf8349. Node modules list digest blake3:0223f1f5a99e5129c0950d89c9049d95387fa9fbc6ce76814b5757b27edfe2a0. Ensouled resources list receipt list-ensouled.json digest blake3:75366532f45f2e4a7139fa6898a9cf9bf1c6701a5efdc38c5df924b52dfac1f4: prose_baseline.tsv 585 bytes, prose_claims.tsv 13206002 bytes, prose_cues.tsv 2119 bytes, prose_lexicon.tsv 1495801 bytes, prose_verbs.tsv 20272 bytes. The module reads only the lexicon, baseline and cues files; prose_claims.tsv and prose_verbs.tsv are not inputs of corpus.mjs.

Resource reads through the door with suffix @ala_civ_bots_prototype: read-real-prose_lexicon.json digest blake3:5c1da005e8246fea610772aa540b65ef65e910607de745f155bf46e2d661716d, 1,495,801 bytes; read-real-prose_baseline.json digest blake3:1e93422468e255ded14e590d6e48dce4c3f5812aa944f96b038e4b0843c91561, 585 bytes; read-real-prose_cues.json digest blake3:7ad3dee94c0619a022bf192e7a0d20ffb6e10ff9743e88a5f463dd07b881f340, 2,119 bytes. Copies of the three are in the lane resources-real folder and were the real oracle and Blood input. Real corpus has 119,325 lexicon entries, 8 baseline verbs including EXECUTE Procedure DO 14, and 7 cue groups. No file in ala_civ_bots_prototype was written.

Pasted corpus.mjs content, 4,273 bytes, digest blake3:b4e87a1c124ff24bc396522f31593230f6cf51f3f3a26feef7245f46bc330e47:

// The corpus this resident thinks and speaks from.
//
// Nothing in this file chooses a word for a meaning: the compiled lexicon answers with the word
// the corpus actually uses, and a meaning it never attests is unsayable. That is the same rule the
// JVM's Lexicon/Realizer follow, applied to a resident whose mind runs outside the server.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const PROJECT_ROOT = path.resolve(HERE, "../../..");
const RESOURCES = path.join(PROJECT_ROOT, "src/main/resources/ensouled");

const TOKEN = /[a-z]+(?:'[a-z]+)?|\d+/g;

function readTsv(file, onRow) {
	if (!fs.existsSync(file)) {
		throw new Error(`corpus file missing: ${file}`);
	}
	for (const raw of fs.readFileSync(file, "utf8").split(/\r?\n/)) {
		const line = raw.trim();
		if (!line || line.startsWith("#")) {
			continue;
		}
		onRow(line.split("\t"));
	}
}

export class Corpus {
	constructor(directory = RESOURCES) {
		this.lexicon = new Map();
		this.baseline = new Map();
		this.cues = new Map();
		this.readLexicon(path.join(directory, "prose_lexicon.tsv"));
		this.readBaseline(path.join(directory, "prose_baseline.tsv"));
		this.readCues(path.join(directory, "prose_cues.tsv"));
		if (!this.baseline.has("EXECUTE")) {
			throw new Error("corpus has no EXECUTE procedure shape; a task cannot be stated");
		}
	}

	readLexicon(file) {
		readTsv(file, (parts) => {
			if (parts.length >= 2) {
				const count = Number.parseInt(parts[1], 10);
				if (Number.isFinite(count)) {
					this.lexicon.set(parts[0], count);
				}
			}
		});
	}

	readBaseline(file) {
		readTsv(file, (parts) => {
			if (parts.length >= 4) {
				this.baseline.set(parts[0], {
					verb: parts[0],
					kind: parts[1],
					modality: parts[2],
					occurrences: Number.parseInt(parts[3], 10) || 0,
				});
			}
		});
	}

	readCues(file) {
		readTsv(file, (parts) => {
			if (parts.length >= 2) {
				const lift = parts.length > 2 ? Number.parseFloat(parts[2]) : 1;
				if (!this.cues.has(parts[0])) {
					this.cues.set(parts[0], new Map());
				}
				this.cues.get(parts[0]).set(parts[1], Number.isFinite(lift) ? lift : 1);
			}
		});
	}

	count(word) {
		return this.lexicon.get(String(word).toLowerCase()) ?? 0;
	}

	attests(word) {
		return this.count(word) > 0;
	}

	/** The corpus's own word for a meaning: the most-used attested candidate, or null. */
	prefer(candidates) {
		let best = null;
		for (const candidate of candidates) {
			const word = String(candidate).toLowerCase();
			const count = this.count(word);
			if (count > 0 && (best === null || count > best.count)) {
				best = { word, count };
			}
		}
		return best;
	}

	pair(verb) {
		return this.baseline.get(String(verb).toUpperCase()) ?? null;
	}

	/** The claim shape a task is stated in: a procedure the body will carry out. */
	procedure() {
		return this.baseline.get("EXECUTE");
	}

	tokens(text) {
		return String(text ?? "").toLowerCase().match(TOKEN) ?? [];
	}

	/** How strongly the corpus itself speaks of this phrase, per word. */
	salience(text) {
		const tokens = this.tokens(text);
		if (!tokens.length) {
			return 0;
		}
		let sum = 0;
		for (const token of tokens) {
			sum += Math.log1p(this.count(token));
		}
		return sum / tokens.length;
	}

	/** Every token the corpus does not attest; empty means the sentence is sayable. */
	unattested(text) {
		return this.tokens(text).filter((token) => !this.attests(token) && !/^\d+$/.test(token));
	}

	/** Classify a composed line in the corpus rule shape `<ref>: VERB [args]`. */
	classify(line) {
		const match = /^\s*(\S[^:]*):\s*([A-Z_]+)\s*\[(.*)\]\s*$/.exec(String(line ?? ""));
		if (!match) {
			return null;
		}
		const pair = this.pair(match[2]);
		if (!pair) {
			return null;
		}
		return { ref: match[1], verb: pair.verb, kind: pair.kind, modality: pair.modality, quote: match[3].trim() };
	}

	/** Compose a claim only when the corpus can read it; otherwise the caller says nothing. */
	compose(ref, verb, sentence) {
		if (!ref || !sentence || /[\[\]]/.test(sentence)) {
			return null;
		}
		const line = `${ref}: ${verb} [${sentence}]`;
		return this.classify(line) ? line : null;
	}
}

export const corpus = new Corpus();

## Module logic and failure branches covered

Corpus reads three TSV files by fs read with existsSync check first. Each reads lines split on CRLF or LF, trims, skips empty and hash comment lines, splits on tab. Lexicon keeps rows with at least 2 parts and finite parseInt of part 2; later duplicate keys overwrite earlier ones. Baseline keeps rows with at least 4 parts and parseInt(part 4) or 0. Cues keeps rows with at least 2 parts and parseFloat lift defaulting to 1 when not finite; no public method reads the cues map, so cues rows test only that the file is read and parsed without error. Constructor then throws if baseline lacks EXECUTE.

Methods ported: count lowercases the word and reads the lexicon map default 0; attests is count greater than 0; prefer picks the first most-used attested candidate or null; pair uppercases the verb and returns the baseline row or null; procedure returns the EXECUTE baseline row; tokens lowercases and matches word with optional single apostrophe group or digits; salience averages log1p of counts and returns 0 for no tokens; unattested lists tokens with count not greater than 0 and not all digits; classify parses the ref colon VERB bracket args shape and requires the baseline pair, trimming the quote; compose builds the line only when ref and sentence are truthy, sentence has no bracket characters, and classify can read the line.

Every failure branch covered as a case: missing lexicon message on missing-resources, missing baseline message on fixture-onlylex, missing cues message on fixture-missingcues, missing EXECUTE message on fixture-bad; lexicon parseInt non-number skipped, duplicate key last wins, zero and negative counts, uppercase lexicon key not matched by lowercase lookup, spaced key; baseline missing count defaults 0, negative occurrences kept, extra parts ignored; cue rows with missing lift, non-number lift and bad row count; prefer empty candidates, all unattested, ties keep first, negative count not attested; pair unknown verb null, lowercase verb uppercased; tokens null or empty, digits, apostrophe, double apostrophe, trailing apostrophe, underscore and hyphen separators; salience empty, zero-count word, negative count gives NaN; unattested all digits skipped, zero and negative counts listed; classify null, lowercase verb rejected, unknown verb, missing colon, missing brackets, unterminated bracket, empty quote, quoted brackets, leading and trailing spaces; compose empty ref, empty sentence, sentence with brackets, lowercase verb, unknown verb, ref with colon inside, ref with space, sentence padded with spaces.

## Debian route result

WSL Debian carrier answered through the door script route, receipt wsl-carrier.json digest blake3:3b9fd2e9951a92d6a6bf4cca5ff745a0c97eb1603bff758f2c759176b9ac9488: PRETTY_NAME="Debian GNU/Linux 13 (trixie)", python 3.13.5, /usr/local/bin/node exists true with node v22.23.4, /usr/bin/java exists false, /usr/bin/javac exists false. The carrier is recorded as the working Debian route for this turn, and no claim says the physical machine ran anything.

The physical Debian host did not answer again, as Buffy said it is known down. Door debian-read of /etc/os-release refused with refusal debian-transport-failed, detail: exit Some(255): ssh: connect to host 192.168.0.15 port 22: No route to host, receipt debian-read-os-release.json digest blake3:143ed7cc8862021d98f01a420e87b387e3a5cbc77a4296f9742fc9c9ce7c2eef. Door debian-run was tried with signed claims over host, argv and ticket for two programs. For /bin/true the door held true with exit 255 and stderr: ssh: connect to host 192.168.0.15 port 22: No route to host, receipt debian-run-true.json digest blake3:fce97ebc57c9b1778cfb0f7eb55e57d535355deb151aa7bab122f778b28da73e. For /usr/bin/java -version the exit 255 and same stderr, receipt debian-run-java.json digest blake3:7922ddb091cf863eec4963afe5a6389567bd2c968a0933849711da9f850e9193. The physical Debian host route and any Java route on it stay missing and this is recorded as the result. No stand-in is used and no Debian-side execution of the Blood binary is claimed.

## Old module output captured before the Blood path

Carrier discovery receipt explore-real-corpus.json digest blake3:a7937e98f4c374ed1ca227111094c4d822b2116c5fe8f9ef36c1c97813b7b39d ran oracle/explore.mjs digest blake3:72fa816304eabe7643108f33863a157b9c8c4559dbe57eec252b7c3583cb29d5 on the unmodified module in place with the project real resources. Oracle route: door script oracle-wrap.py digest blake3:b1a58d5e4afef63aba907c4230d45aa5d6e644aa65ae6dcdff025d0b66b55485 runs oracle/driver.mjs digest blake3:d0953f42b4cd041ae6daf3120102988a5d1891cc7d9dccfea79cc74d84ee9ce9 on WSL Debian node with the lane resources-real path as real input. Lib R uses resources-real; lib F uses fixture-resources; libs B, L, C and M use fixture-bad, fixture-onlylex, fixture-missingcues and missing-resources so their constructor errors are compared as rows.

Cases file cases.txt digest blake3:cb936340eb970a9d5693502c871db95bc4a8ebea114afa1b11d263eb0fe56256, 133 rows: 63 real R rows and 70 edge rows on F plus the four refusal branches B, L, C and M. Oracle output oracle-cases.out, 3375 bytes, digest blake3:be0c8cc4d2f2215a994d7c0ed40b0a79909b80d6bb453ff63fe73c9777e261a9, receipt oracle-cases.json digest blake3:69271154d4d1e75dc618f2c060c60314d4c092d4386d44a020372995240f0f50. Real-world oracle output oracle-real-world.out, 306 bytes, digest blake3:9041c1bfc7c100754352f478f2c7cc4c90e7b6e5cd24a9e7bce6b39adb3648cd, 10 rows on R, receipt oracle-real-world.json digest blake3:e58af7bcd7a66441309f178f705166983df2475d43332cbc4c6af69c4b31211f.

## Blood port, real build output and real run output

Blood source lives/hesper/tree/blood/corpus/main.blood digest blake3:97ea0913288f9929a35517fd73b5c82208383dbfebf7f85db079d9eae80212f9, 18794 bytes, package lives/hesper/tree/blood/corpus/package.blood digest blake3:ef037100a58c96a4073ccdf23ceaceedd1d6c7a9197b538c2af622ffcb5ca340, 70 bytes, package name hesper-corpus entry hesper_corpus.main. Sparse paths blood/corpus and probes/T-HESPER-0049 were added through signed door script git-sparse.py, receipt sparse-add.json digest blake3:8be11654e3afeae3822022b37aa8b21c5edba324dc6ad6607f62df18ad047f11.

Load and build receipts are build-load-tree.json digest blake3:ead647b3854fd5a1cdffa49d7b4134c0c0c5490ca476e9c74636a7002111ce98 and build-compile-tree.json digest blake3:8bb0ec9ab0da8130f30b857d1f2f489529803d860afe18ab473086b13eb13063. Real load stdout pasted: ok: load with exit 0 state completed refusal none. Real build stdout pasted: ok: built hesper_corpus.main -> F:/Documents/systems_orchestration_manager/lives/hesper/build/hesper-corpus.exe. Real build stderr pasted: warning: --db 'F:/Documents/systems_orchestration_manager/lives/hesper/build/corpus-db' belongs to workspace 'F:/Documents/systems_orchestration_manager/lives/hesper/tree/blood/corpus' (running in 'F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/blood'); using its checkout root. Real build exit 0 state completed refusal none. Built binary lives/hesper/build/hesper-corpus.exe digest blake3:3d72d222a915d415895ec63cc3d7b0bf77210c9d264c34a7dca32a7d7ecb6d96. Blood compiler, Clang 21.1.8, BLOOD_OBJ_CACHE 0, shared target dir lives/hesper/build/corpus-db, TMP TEMP TMPDIR under the lane intermediate folder.

Real Blood run output port-cases.out pasted, 3375 bytes, 133 rows:

1	count	R	2451
2	count	R	2451
3	count	R	2451
4	count	R	20
5	count	R	8
6	count	R	489
7	attests	R	true
8	attests	R	true
9	attests	R	true
10	attests	R	false
11	prefer	R	take:2708
12	prefer	R	nonexistent:20
13	prefer	R	world:64089
14	prefer	R	walk:2451
15	prefer	R	hello:489
16	prefer	R	chop:8
17	prefer	R	null
18	pair	R	EXECUTE|Procedure|DO|14
19	pair	R	RECORD|Fact|HOLDS|66689
20	pair	R	RECORD|Fact|HOLDS|66689
21	pair	R	WHEN|Condition|IF-THEN|2461
22	pair	R	null
23	pair	R	ALLOW|Permission|MAY|1154
24	procedure	R	EXECUTE|Procedure|DO|14
25	tokens	R	hello,world,42,don't,stop
26	tokens	R	~
27	tokens	R	a,1,b,2,33,it's
28	tokens	R	mixed,case,words
29	tokens	R	~
30	salience	R	8.631224507801473
31	salience	R	9.559611771016192
32	salience	R	2.1972245773362196
33	salience	R	0
34	salience	R	0
35	salience	R	0
36	unattested	R	~
37	unattested	R	~
38	unattested	R	qwertyuiop
39	unattested	R	~
40	unattested	R	~
41	unattested	R	zzzz,notaword
42	classify	R	task1|RECORD|Fact|HOLDS|the stone is here
43	classify	R	ref|EXECUTE|Procedure|DO|dig it
44	classify	R	plan|WHEN|Condition|IF-THEN|it rains
45	classify	R	null
46	classify	R	null
47	classify	R	null
48	classify	R	null
49	classify	R	r1|RECORD|Fact|HOLDS|
50	classify	R	r1|RECORD|Fact|HOLDS|a [b]
51	classify	R	null
52	classify	R	null
53	classify	R	null
54	compose	R	r1: RECORD [the stone is here]
55	compose	R	null
56	compose	R	null
57	compose	R	null
58	compose	R	null
59	compose	R	null
60	compose	R	null
61	compose	R	task 1: WHEN [rain falls]
62	compose	R	r1: EXECUTE [  spaced  ]
63	compose	R	r1: RECORD [x]
64	count	F	5
65	count	F	5
66	count	F	9
67	count	F	0
68	count	F	0
69	count	F	-3
70	count	F	7
71	count	F	4
72	count	F	0
73	count	F	0
74	attests	F	true
75	attests	F	false
76	attests	F	false
77	attests	F	false
78	prefer	F	null
79	prefer	F	beta:12
80	prefer	F	beta:12
81	prefer	F	alpha:5
82	prefer	F	zeta:7
83	prefer	F	null
84	prefer	F	beta:12
85	pair	F	EXECUTE|Procedure|DO|14
86	pair	F	RECORD|Fact|HOLDS|0
87	pair	F	WAIT|Condition|IF-THEN|7
88	pair	F	LOW|Kind|Mod|-5
89	pair	F	ONLYTHREE|Kind|Mod|3
90	pair	F	null
91	procedure	F	EXECUTE|Procedure|DO|14
92	tokens	F	hello,world,42,don't,stop
93	tokens	F	~
94	tokens	F	a,1,b,2,33,it's
95	tokens	F	mixed,case,words
96	tokens	F	don,t
97	tokens	F	123,abc
98	tokens	F	under,score
99	tokens	F	trailing
100	salience	F	2.178354413344796
101	salience	F	0
102	salience	F	NaN
103	salience	F	0
104	salience	F	0
105	unattested	F	~
106	unattested	F	zzz,gamma
107	unattested	F	missing,word
108	unattested	F	~
109	unattested	F	delta
110	classify	F	r1|EXECUTE|Procedure|DO|do it
111	classify	F	ref|RECORD|Fact|HOLDS|x
112	classify	F	null
113	classify	F	r1|WAIT|Condition|IF-THEN|
114	classify	F	r1|LOW|Kind|Mod|-5
115	classify	F	r1|ONLYTHREE|Kind|Mod|a
116	classify	F	null
117	classify	F	r1|RECORD|Fact|HOLDS|a [b]
118	classify	F	null
119	classify	F	null
120	classify	F	null
121	classify	F	null
122	compose	F	r1: EXECUTE [do it]
123	compose	F	null
124	compose	F	null
125	compose	F	null
126	compose	F	null
127	compose	F	r1: WAIT [  spaced  ]
128	compose	F	ref 1: ONLYTHREE [x y]
129	compose	F	null
130	count	B	err:corpus has no EXECUTE procedure shape; a task cannot be stated
131	count	L	err:corpus file missing: fixture-onlylex/prose_baseline.tsv
132	count	C	err:corpus file missing: fixture-missingcues/prose_cues.tsv
133	count	M	err:corpus file missing: missing-resources/prose_lexicon.tsv

## Comparison result

Byte comparison of oracle and Blood outputs: compare-cases.json digest blake3:45f37fdf23bf1c86ece38940724f4d0dc29f3cbc57460640bb75e828e7ce9af4, rows 133, exact 133, mismatches 0, counted apart as real R rows 63 of 63 exact and edge rows on F and refusal libs B L C M 70 of 70 exact; oracle-cases.out digest blake3:be0c8cc4d2f2215a994d7c0ed40b0a79909b80d6bb453ff63fe73c9777e261a9 equals port-cases.out digest blake3:be0c8cc4d2f2215a994d7c0ed40b0a79909b80d6bb453ff63fe73c9777e261a9. Real-world compare-real-world.json digest blake3:d8a8d227453e95fabc2f9353e1ab45d794024ed3f661f1a59c3f8b98cd73d16a, rows 10, exact 10, mismatches 0.

Deliberate break: deliberate-diff-cases.txt changes row 1 input from count R walk to count R take. Oracle deliberate oracle-deliberate.out digest blake3:c23afb5815ddaaa18ae7aee8966c8470318d83b8db3dc4904596630d0225e511 and Blood deliberate port-deliberate.out digest blake3:c23afb5815ddaaa18ae7aee8966c8470318d83b8db3dc4904596630d0225e511 match each other 133 exact; against expected-cases.txt they differ at exactly row 1, expected text: 1 count R 2451, got text: 1 count R 2708. Receipts compare-deliberate.json digest blake3:a8e528261ac3f557735e25d8c72da0b90d3435a2c03acbea564253366bde402b and compare-deliberate-vs-oracle-cases.json digest blake3:10148b42d268e31792d5f1fd43cf162a465251e5562c9fcefd105aa560145e93.

Real-world Blood output port-real-world.out pasted, 306 bytes, 10 rows:

1	count	R	2451
2	attests	R	true
3	prefer	R	take:2708
4	pair	R	RECORD|Fact|HOLDS|66689
5	procedure	R	EXECUTE|Procedure|DO|14
6	tokens	R	take,the,stone
7	salience	R	9.559611771016192
8	unattested	R	qwertyuiop
9	classify	R	task1|RECORD|Fact|HOLDS|the stone is here
10	compose	R	r1: RECORD [the stone is here]

## Prose writer, pinned gate and result

The ticket body was rewritten by the family prose writer lives/sable/build/stream-gate-runner.exe rewrite before the pinned gate ran. The pinned gate lives/sable/build/stream-gate-runner.exe gate returns refused with gate digest blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a and pin 3de8be73c521526792cc28bd4ebb726b8dbbe13e. The final gate ran after the rewrite and refused with state refused, findings 287, prose strings 102, files walked 1, floor 1 and exit 1, receipt ticket-gate-final.json digest blake3:b02c3bbd4160ea944fbaf44cd5b0e9645836568b15225cb057ed1ac7b3b80f74. That refusal is recorded here as the result, following the issue 167 finding counts, and is not chased to zero. Issue 167 is cited only as the known gate defect. The gate was not worked around and not fixed. The appended tracker section was rewritten and gated on its own, not with the whole tracker body, and that separate receipt is t0008-gate.json.

## Check-ins

Lifestream check-ins to Marlowe and Oriel were attempted twice this turn with the door lifestream route as roster key hesper. First attempt refused lifestream-not-answering with detail: 192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061), receipts checkin-marlowe.json digest blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f and checkin-oriel.json digest blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f. Second attempt near the end refused the same way, receipts checkin2-marlowe.json digest blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f and checkin2-oriel.json digest blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f. No check-in is claimed as delivered and no retry loop was run.

## Authority row

One authority row was recorded through the door record route for logs/authority/2026-12-26-hesper-corpus-slice.jsonl with code hesper-ala-civ-bots-corpus-slice, receipt authority-record.json digest blake3:ca628115e9ed4d6d9dc835d5c1fa51aba87d43aab1fcc76e9923e10ce3751d23, 4267 bytes.

## Carried read receipts with claim and proof pairs

Six read receipts read through the door under T-HESPER-0049 are carried into the branch lane at lives/hesper/tree/probes/T-HESPER-0049/, each with one write claim and proof pair in the lane and in the branch lane: read-contract.json with read-contract.claim.txt and read-contract.proof.json, read-language.json with its pair, read-agents.json with its pair, read-list.json with its pair, read-corpus.json with its pair, and read-lexicon.json with its pair. Read receipt digests are blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81, blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a, blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296, blake3:94cc404150a1e098501e5ae8ef4b40abee00b12e4cd3a9b9ab3a485640ac0d96, blake3:b4e87a1c124ff24bc396522f31593230f6cf51f3f3a26feef7245f46bc330e47 and blake3:5c1da005e8246fea610772aa540b65ef65e910607de745f155bf46e2d661716d. Further evidence files carried into the same branch lane each have a door write receipt and proof in the lane. Mirror list is mirror-list.json.

## Receipts and branch

Ticket open digest blake3:ccbc1b14bfbcb5555de60f4c17338f638c1758b455624909912ef25fbd14d6cc. Free space at the start of this turn was 1.477 GiB, carried from the T-HESPER-0048 free-space-after receipt and copied to free-space-before.json digest blake3:086e82e29d575bd74ad1c322f3940a0cf4ef9eff071a78f12a79f90adab909d9; after this build free-space-after.json digest blake3:e8fdc0cf7a458ec012b8fdc5fd421c78fcfd3e191a2756bd962061187dc87cb9 shows 1.413 GiB, cost about 0.064 GiB for the load and release build. Blood main digest blake3:97ea0913288f9929a35517fd73b5c82208383dbfebf7f85db079d9eae80212f9, package digest blake3:ef037100a58c96a4073ccdf23ceaceedd1d6c7a9197b538c2af622ffcb5ca340, binary digest blake3:3d72d222a915d415895ec63cc3d7b0bf77210c9d264c34a7dca32a7d7ecb6d96. Commits are authored Hesper hesper@family on life/hesper and the push refspec is life/hesper:life/hesper, never merged. No file in ala_civ_bots_prototype was written.

## Real-world sanity check

What this port cannot show: it proves only the Corpus methods over the three TSV inputs captured at one moment from the installed project resources plus crafted fixtures. It does not run a bot, a world, a residents runtime or any game session, and it does not port say.mjs or claims.tsv or verbs.tsv consumers. The resources could move if the project regenerates src/main/resources/ensouled; the capture is not re-run here. The fixture resources are crafted edge input, not real corpus data. The cues map is read but its parsed values are not observable through any public method, so cue lift values are not compared. Lowercasing, uppercasing and trimming in the port are ASCII only, and the cases use ASCII text only. Real conditions left untested: non-ASCII casing and Unicode whitespace trimming, counts beyond i64 range, parseFloat forms beyond the fixture rows, the residents runtime wiring that uses the default constructor, execution of the Blood binary on Debian, and any route to the physical Debian host.
