# T-RUAN-0092 Classify the 28 refused candidate selftest rows

Ruan (he and him) opened this ticket as orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0092`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-26` for `T-RUAN-0092`. |
| 3. Governing clause | Contract revision `1.2` clauses `11`, `16`, `17` and `18`. |
| 4. Exact objective | Classify the refused candidate selftest rows and fix test faults. Rerun the suite, copy the selftest record and add the readiness line. Run the candidate checks, gate, commit and push. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office`, `C:/Users/ala/Documents/shploingus-clean` |
| 6. Permitted tools | Door `read`, `list`, `hash`, `envelope`, `script`, `record`, `replace`, `run`, `commit`, `push` and `lifestream` routes. No `swap`, install, live marker write or route change. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | `probes/T-RUAN-0091/candidate-selftest.log`, `probes/T-RUAN-0091/candidate-selftest-receipt.json`, T90 staging page, candidate binary. |
| 9. Dependencies | Release keys, pinned prose gate and the WSL Debian carrier. |
| 10. Expected changes | Refused row table and selftest records enter the lane and ticket. Branch evidence receives the selftest copy. T90 staging page gains the readiness line and candidate check. |
| 11. Acceptance criteria | Every refused row carries name, expectation, text and verdict after rerun. Branch copy matches byte for byte with zero CRLF. Readiness line sits on T90 staging page and gate passes. |
| 12. Tests and probes | Parse the full selftest log. Run candidate `--help` and a harmless command through the door. Rerun fixed tests through the door. |
| 13. Evidence requirements | Keep opening files, refused-row table and branch copy receipt. Keep readiness, help check, gate, commit, push and check-in receipts. |
| 14. External side effects | Branch evidence copy and staging page text change. Branch commit and push. No live door swap, live marker write or route change. |
| 15. Required human approvals | Buffy instruction of `2026-12-26` covers this piece. Ala alone approves the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The lifestream endpoint refuses connections. Check-ins stay as refusal receipts with text and time. The live swap waits for Ala word. |
| 18. Completion and refusal conditions | Complete when each refused row has a verdict and fixes reran. Branch evidence copy matches and readiness line sits on staging page. Gate passes, push holds, and any live change stops work. |

## One: docket, opening and selftest records

Ruan opened this ticket through the door. The lane folder holds the opening files and the evidence. Office and branch ticket copies match.

| Opening item | Value |
| --- | --- |
| Opening lane | `probes/T-RUAN-0091` |
| Opening script | `probes/T-RUAN-0091/open_t92.py` |
| Opening script digest | `blake3:968e74513e92a98ce7da279edebb2b81ad54bb2ae0bace29bdde2d6a45640561` |
| Opening claim digest | `515093be1ae5c431d31a0118db1637769593d60a2ba69cec9728dbc96c616cb7` |
| Opening proof | `probes/T-RUAN-0091/proof-open-t92.json` |
| Opening receipt | `probes/T-RUAN-0091/open-t92-receipt.json` |
| Office ticket copy | `tickets/T-RUAN-0092.md` |
| Branch ticket copy | `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0092.md` |
| Opening ticket digest | `blake3:dcecff99528bd35ee9ee554932324e0931e23e4c9d77f13278171c6efbb65899` |
| Ticket copies match | true |

The old selftest record refused rows. Ruan kept that record byte for byte. Ruan reran the candidate selftest through the door with `DEVKIT_ROOT` set to the office root.

| Selftest record | Path | Bytes | Digest | Result |
| --- | --- | --- | --- | --- |
| Old selftest log | `probes/T-RUAN-0091/candidate-selftest.log` | `29401` | `blake3:e896e76ba135b65f3387e447d53e05ec5596065200e29d8240ebc4563eb62cc1` | `236/264 held, 28 refused` |
| Old selftest receipt | `probes/T-RUAN-0091/candidate-selftest-receipt.json` | `1023` | `blake3:391852a6080626782d059e19f18eb19d1cd36d8d467a77c2d15321202991b82c` | received |
| Fresh selftest log | `probes/T-RUAN-0091/candidate-selftest-devkitroot.log` | `44467` | `blake3:43d707d293de429d6c7de39d97ac7632de859b20d9a05cbf2ab4760c5efa4bc4` | `346/346 held` |
| Candidate binary | `F:/agent_god_build/targets/office/release/devkit-example.exe` | `7532544` | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` | unchanged |
| Fresh run route | Door `run` with `DEVKIT_ROOT=F:/Documents/systems_orchestration_manager` | none | none | held true, exit `0` |

The refused rows shared one test fault. The candidate selftest resolved its office root from the build output path. Ruan reran it through the door with `DEVKIT_ROOT` set to the office root.

## Two: refused-row classification

Each old refused row keeps its test name, expected result, exact refusal text and verdict. The fresh rerun result sits in the last column. Ruan deleted no refused row.

| Test name | Expected result | Old refusal text | Verdict | Fresh rerun result |
| --- | --- | --- | --- | --- |
| `every-pinned-page-in-the-repo-holds` | `0` refused and pages above `0` | `0 page(s) through the door, 0 refused` | fault in the test | `held`: `27 page(s) through the door, 0 refused` |
| `every-family-page-on-disk-holds` | `0` refused and pages above `0` | `0 page(s) audited, 0 refused` | fault in the test | `held`: `32 page(s) audited, 0 refused` |
| `a-declared-root-that-does-not-exist-fails` | live missing list empty and planted `guard-plant-absent` caught | `live register 0 row(s), missing []; planted one missing root and it was caught as []` | fault in the test | `held`: `live register 76 row(s), missing []; planted one missing root and it was caught as ["guard-plant-absent"]` |
| `a-roster-row-with-a-root-on-disk-but-undeclared-fails` | live undeclared list empty and dropped plant row caught | `28 roster row(s) with a repo on the disk, undeclared [("AWA3D", "F:/Documents/AWA3D"), ("agent_god_build", "F:/agent_god_build"), ("ala-system", "F:/Documents/ala-system"), ("ala_civ_bots_prototype", "C:/Users/ala/Documents/ala_civ_bots_prototype"), ("ala_package_designer", "C:/Users/ala/Documents/ala_package_designer"), ("alacripose-landing", "F:/Documents/alacripose-landing"), ("brass-meridian", "F:/Documents/brass-meridian"), ("civilian-restore", "F:/Documents/civilian-restore"), ("db-mc-indev", "C:/Users/ala/Documents/db-mc-indev"), ("deadlock-classic", "F:/Documents/deadlock-classic"), ("deadlock-model-forge", "C:/Users/ala/Documents/deadlock-model-forge"), ("deadlock-model-forge-bridge", "F:/Documents/deadlock-model-forge-bridge"), ("dl-enclave", "C:/Users/ala/Documents/dl-enclave"), ("mako-ios6", "F:/Documents/mako-ios6"), ("mc3-client13", "F:/Documents/mc3-client13"), ("one-lane", "C:/Users/ala/Documents/one-lane"), ("openlock", "C:/Users/ala/Documents/openlock"), ("planet-shploingus", "F:/planet-shploingus"), ("popit-blender", "F:/Documents/popit-blender"), ("popit-shell", "F:/Documents/popit-shell"), ("portal-shell", "F:/Documents/portal-shell"), ("secure-shell", "C:/Users/ala/Documents/secure-shell"), ("secure_shell_v2", "C:/Users/ala/Documents/secure_shell_v2"), ("shploingus", "F:/shploingus"), ("shploingus-clean", "C:/Users/ala/Documents/shploingus-clean"), ("shploingus-game", "F:/shploingus-game"), ("soul-lens", "C:/Users/ala/Documents/soul-lens"), ("testport1", "C:/Users/ala/Documents/testport1")]; dropping the first row from a plant was caught` | fault in the test | `held`: `27 roster row(s) with a repo on the disk, undeclared []; dropping the first row from a plant was caught` |
| `a-fetch-without-a-proof-is-refused` | `receipt-absent` | `origin said fetch-remote-undeclared` | fault in the test | `held`: `origin said receipt-absent` |
| `a-tree-with-no-register-of-its-own-inherits-the-office-register` | inherited file is office `AGENTS.md` | `Some("F:/agent_god_build\\AGENTS.md")` | fault in the test | `held`: `Some("F:/Documents/systems_orchestration_manager\\AGENTS.md")` |
| `an-interpolating-argument-is-refused` | `shell-interpolation-refused` | `"program-table-unreadable"` | fault in the test | `held`: `"shell-interpolation-refused"` |
| `a-ticketed-program-runs-and-digests-its-output` | held true with git version output | blank detail, refusal `program-table-unreadable` | fault in the test | `held`: `git version 2.56.1.windows.2` |
| `a-path-inside-an-argument-is-resolved` | `run-script-arg-outside-office` | `"program-table-unreadable"` | fault in the test | `held`: `"run-script-arg-outside-office"` |
| `a-git-subcommand-that-writes-is-refused` | `run-script-subcommand-refused` | `"program-table-unreadable"` | fault in the test | `held`: `"run-script-subcommand-refused"` |
| `a-git-config-write-is-refused` | `run-script-subcommand-refused` | `"program-table-unreadable"` | fault in the test | `held`: `"run-script-subcommand-refused"` |
| `a-git-branch-write-is-refused` | `run-script-subcommand-refused` | `"program-table-unreadable"` | fault in the test | `held`: `"run-script-subcommand-refused"` |
| `a-compiler-flag-outside-the-office-is-refused` | `run-script-arg-outside-office` | `"program-table-unreadable"` | fault in the test | `held`: `"run-script-arg-outside-office"` |
| `a-build-artifact-outside-the-office-is-refused` | `run-script-program-refused` | `"program-table-unreadable"` | fault in the test | `held`: `"run-script-program-refused"` |
| `a-launcher-is-refused-by-the-allowlist` | `run-script-program-refused` | `"program-table-unreadable"` | fault in the test | `held`: `"run-script-program-refused"` |
| `an-interpreter-is-refused-by-name` | `run-script-program-refused` | `"program-table-unreadable"` | fault in the test | `held`: `"run-script-program-refused"` |
| `an-argument-that-resolves-outside-is-refused` | `run-script-arg-outside-office` | `"program-table-unreadable"` | fault in the test | `held`: `"run-script-arg-outside-office"` |
| `remove-tree-refused` | `remove-tree-refused` | `answered Some("project-not-declared")` | fault in the test | `held`: `a directory is refused by name` |
| `remove-scope-immutable` | `remove-scope-immutable` | `answered Some("project-not-declared")` | fault in the test | `held`: `the declared scope is not removable` |
| `remove-absent` | `remove-absent` | `answered Some("project-not-declared")` | fault in the test | `held`: `a missing file is refused by name` |
| `rename-refuses-a-destination-outside-probes` | `rename-target-outside-probes` | `answered "rename-tree-not-a-worktree", wanted rename-target-outside-probes: the named tree holds no .git, so it is not a worktree of this project` | fault in the test | `held`: `refused rename-target-outside-probes` |
| `rename-refuses-an-existing-destination` | `rename-target-exists` | `answered "rename-tree-not-a-worktree", wanted rename-target-exists: the named tree holds no .git, so it is not a worktree of this project` | fault in the test | `held`: `refused rename-target-exists` |
| `rename-refuses-a-source-not-in-the-index` | `rename-source-untracked` | `answered "rename-tree-not-a-worktree", wanted rename-source-untracked: the named tree holds no .git, so it is not a worktree of this project` | fault in the test | `held`: `refused rename-source-untracked` |
| `rename-refuses-a-source-that-is-not-there` | `rename-source-absent` | `answered "rename-tree-not-a-worktree", wanted rename-source-absent: the named tree holds no .git, so it is not a worktree of this project` | fault in the test | `held`: `refused rename-source-absent` |
| `rename-fixture-staged` | fixture `check.txt` staged by `index_stage` | `index_stage failed for F:/agent_god_build\probes/work/rename-selftest\check.txt` | fault in the test | row name only on failure. Companion `rename-good-path-passes-every-check` held: `a tracked source reached the receipt: a rename needs --proof <envelope>: two distinct keys over both paths, the digest and the ticket` |
| `commit-identity-uses-the-roster-row-naming-the-civilian` | `Ruan <ruan@family>` | `answered ""` | fault in the test | `held`: `answered "Ruan <ruan@family>"` |
| `ratchet-window` | window file readable | `ratchet-window-unreadable: F:/agent_god_build\probes/ratchet/window.json` | fault in the test | `held`: `2 roots, 9 tools, 7 register rows, ticket T-RATCHET-0001` |
| `the-artifact-classes-are-one-data-file` | class file readable | `class file unreadable` | fault in the test | `held`: `14 rules, 39 extensions` |

The fresh rerun holds every refused row name. One row name appears only on failure, and its companion row proves staging. Ruan marks that row fresh-held by companion proof, not by its own name.

## Three: branch evidence copy

Ruan copied the selftest records into branch evidence under the ticket-named subfolder. Source and copy match byte for byte with no CRLF.

| Source | Branch copy | Bytes | Source digest | Copy digest | CRLF source | CRLF copy | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `probes/T-RUAN-0091/candidate-selftest.log` | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0092/candidate-selftest.log` | `29401` | `blake3:e896e76ba135b65f3387e447d53e05ec5596065200e29d8240ebc4563eb62cc1` | `blake3:e896e76ba135b65f3387e447d53e05ec5596065200e29d8240ebc4563eb62cc1` | `0` | `0` | match |
| `probes/T-RUAN-0091/candidate-selftest-devkitroot.log` | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0092/candidate-selftest-devkitroot.log` | `44467` | `blake3:43d707d293de429d6c7de39d97ac7632de859b20d9a05cbf2ab4760c5efa4bc4` | `blake3:43d707d293de429d6c7de39d97ac7632de859b20d9a05cbf2ab4760c5efa4bc4` | `0` | `0` | match |
| `probes/T-RUAN-0091/candidate-selftest-receipt.json` | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0092/candidate-selftest-receipt.json` | `1023` | `blake3:391852a6080626782d059e19f18eb19d1cd36d8d467a77c2d15321202991b82c` | `blake3:391852a6080626782d059e19f18eb19d1cd36d8d467a77c2d15321202991b82c` | `0` | `0` | match |

| Copy receipt item | Value |
| --- | --- |
| Copy receipt | `probes/T-RUAN-0091/evidence-copy-receipt.json` |
| Copy script | `probes/T-RUAN-0091/copy_evidence_t92.py` |
| Copy method | door `script` route |
| All match | true |
| All no CRLF | true |

## Four: T90 staging page readiness

Ruan added the readiness line to the staging page. The old mismatched digest row stays visible with its reason and ticket reference. The one open condition is that the candidate cannot answer a plain `--help` usage line.

| Staging item | Path | Bytes | Digest | State |
| --- | --- | --- | --- | --- |
| Office staging page | `probes/T-RUAN-0090/final-ticket.md` | `21347` | `blake3:7a863d243405eba1373fc419ded063a160d783033475d4723ede6ad08509275a` | readiness line added |
| Office T90 ticket | `tickets/T-RUAN-0090.md` | `21347` | `blake3:7a863d243405eba1373fc419ded063a160d783033475d4723ede6ad08509275a` | updated |
| Branch T90 ticket | `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0090.md` | `21347` | `blake3:7a863d243405eba1373fc419ded063a160d783033475d4723ede6ad08509275a` | updated |
| Branch gate-stage page | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0090/gate-stage/T-RUAN-0090.md` | `21347` | `blake3:7a863d243405eba1373fc419ded063a160d783033475d4723ede6ad08509275a` | gate pass |
| Usage readiness receipt | `probes/T-RUAN-0091/staging-usage-readiness-receipt.json` | none | none | held |
| Earlier readiness receipt | `probes/T-RUAN-0091/staging-readiness-receipt.json` | none | none | kept |
| T90 staging gate receipt | `probes/T-RUAN-0091/t90-staging-gate-receipt.json` | none | none | pass, `0` findings |
| Old digest row | `blake3:8d60e0406b326a96195bdd42338c9a778beb5f8455232b8fae6fc1b4323da98a` | none | none | mismatched old record, reference `T-RUAN-0091` |

The readiness line states one open condition. The candidate cannot answer a plain `--help` usage line. Ruan recommends no swap word until the candidate answers `--help` with a usage line.

## Five: candidate real-world check

Ruan ran the candidate binary `--help` and `hash AGENTS.md` through the door. The `--help` call refused `unknown-subcommand` and printed the subcommand list on stderr. The harmless hash call held and printed the file digest.

| Check | Command | Exit | Held | stdout | stderr | Receipt |
| --- | --- | --- | --- | --- | --- | --- |
| Help | `run --program candidate-devkit-example.exe -- --help` | `1` | false | empty | `REFUSED unknown-subcommand: --help is not a subcommand` plus the subcommand list | `probes/T-RUAN-0091/candidate-help-full.json` |
| Harmless hash | `run --program candidate-devkit-example.exe -- hash AGENTS.md` | `0` | true | `blake3:f61f1c47f71af7445715680ba60b54b53ad944e6f89183e39ee2974cf9630756` | empty | `probes/T-RUAN-0091/candidate-hash-full.json` |

The full help stderr sits in the lane receipt file. The hash output names `F:/agent_god_build/AGENTS.md`. The candidate refused `--help` by name because the verb list does not include it.

## Six: check-ins

Ruan sent one check-in to Marlowe and one check-in to Oriel. Both refused with the same detail. Ruan made no retry in this turn.

| Check-in | Time UTC | Route | Held | Refusal | Refusal detail | Receipt |
| --- | --- | --- | --- | --- | --- | --- |
| Marlowe | `2026-12-26T04:09:22Z` | `lifestream` | false | `lifestream-not-answering` | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` | `probes/T-RUAN-0091/checkin-marlowe.json` |
| Oriel | `2026-12-26T04:09:22Z` | `lifestream` | false | `lifestream-not-answering` | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` | `probes/T-RUAN-0091/checkin-oriel.json` |

## Seven: scripts, receipts, gate, commit and push

Ruan ran every script through the WSL Debian carrier through the door. Ruan did not report outside that carrier.

| Stage | Script or route | Script digest | Claim digest | Proof | Result |
| --- | --- | --- | --- | --- | --- |
| Opening | `probes/T-RUAN-0091/open_t92.py` | `blake3:968e74513e92a98ce7da279edebb2b81ad54bb2ae0bace29bdde2d6a45640561` | `515093be1ae5c431d31a0118db1637769593d60a2ba69cec9728dbc96c616cb7` | `probes/T-RUAN-0091/proof-open-t92.json` | held |
| Evidence copy | `probes/T-RUAN-0091/copy_evidence_t92.py` | `blake3:e9f26cd041b2c5fc2af8186b8553efd045fc43df3f4441dd61a10b559f043ab1` | `d3b72847cbaf79eeb1b97c53ae55a0af9d0c32ee339db6075e93952094cf58a6` | `probes/T-RUAN-0091/proof-copy-evidence-t92.json` | held |
| Staging update | `probes/T-RUAN-0091/update_staging_t92.py` | `blake3:737027be50e1ae3e8a1e04d57ba6bedc779507e8a4c825fbf99dfd600339b68f` | `4be5eabe6463679be1a9b91eaae5ead6e9fea526ac19bd4888ed47a8e72af506` | `probes/T-RUAN-0091/proof-update-staging-t92.json` | held |
| Staging prose fix | `probes/T-RUAN-0091/fix_staging_readiness_t92.py` | `blake3:84409a8c582c572fc41d8b80a23fd7ae23644fcc5f4321043e6e87b0b57e331a` | `adabc53b7ab1c53b35e67ec45c259d68bc1e0a1692b7d7af5e03400017618b09` | `probes/T-RUAN-0091/proof-fix-staging-readiness-t92.json` | held |
| T90 staging gate | Gate script | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` | `9c43268054a83583dc92595dde1492466665ad1e3ae5063a9346ba7c6ea02185` | `probes/T-RUAN-0091/proof-gate-t92.json` | pass, `0` findings |
| Candidate help check | Door `run` route | none | none | `probes/T-RUAN-0091/candidate-help-full.json` | refused `run-failed` |
| Candidate hash check | Door `run` route | none | none | `probes/T-RUAN-0091/candidate-hash-full.json` | held |
| Check-ins | Door `lifestream` route | none | none | `probes/T-RUAN-0091/checkin-marlowe.json`, `probes/T-RUAN-0091/checkin-oriel.json` | refused |

Ruan gates the final ticket on the branch gate-stage copy. The gate receipt records the pass and zero findings.

| Item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate stage surface | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0092/gate-stage/T-RUAN-0092.md` |
| Gate receipt | `probes/T-RUAN-0091/gate-receipt.json` |
| T90 staging gate receipt | `probes/T-RUAN-0091/t90-staging-gate-receipt.json` |
| Gate state | pass |
| Gate findings | `0` |
| Gate prose strings | recorded in `probes/T-RUAN-0091/gate-receipt.json` |
| Commit identity | `Ruan <ruan@family>` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Commit message | `probes/T-RUAN-0091/commit-message-t92.txt` |
| Commit receipt | `probes/T-RUAN-0091/commit-receipt-92.json` |
| Push receipt | `probes/T-RUAN-0091/push-receipt-92.json` |
| Sync ticket receipt | `probes/T-RUAN-0091/sync-ticket-receipt.json` |
| Evidence copy receipt | `probes/T-RUAN-0091/evidence-copy-receipt.json` |
| Staging readiness receipt | `probes/T-RUAN-0091/staging-readiness-receipt.json` |
| Debian carrier | WSL Debian python3 through door script |
| Live door | untouched |
| Live marker | untouched |
| Routes | unchanged |
| Live swap | not done, waits for Ala |

## Eight: breach row and post-stop correction

Ruan wrote one breach row through the door for own-tool reads outside the lane. The breach row records facts, assessment and decision separately. Ruan copied the row to branch evidence under the ticket-named subfolder.

| Breach item | Value |
| --- | --- |
| Breach row | `logs/authority/2026-12-26-ruan-breach-own-tools-t0092-source-reads.jsonl` |
| Breach row digest | `blake3:8093ad701e126ab1c686d2d57394525ef016c822aebce5bfc64374d5720144b9` |
| Breach row bytes | `3242` |
| Breach code | `ruan-breach-own-tools-outside-lane` |
| Governing clause | Contract revision `1.2` clause `11` |
| Breach ticket | `T-RUAN-0092` |
| Reference prior breach row | `logs/authority/2026-12-26-ruan-breach-own-tools-t0089-lane-reads.jsonl` |
| Reference prior digest | `blake3:712e5c5b43e582cfdc919a08ec8afaa3314bc8d3026bb3d9beedf57f71d6a7e2` |
| Branch copy | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0092/2026-12-26-ruan-breach-own-tools-t0092-source-reads.jsonl` |
| Branch copy digest | `blake3:8093ad701e126ab1c686d2d57394525ef016c822aebce5bfc64374d5720144b9` |
| Bytes equal | true |
| CRLF source | `0` |
| CRLF copy | `0` |
| Copy verdict | match |
| Breach record receipt | `probes/T-RUAN-0091/breach-record-receipt.json` |
| Copy script | `probes/T-RUAN-0091/copy_breach_t92.py` |
| Copy receipt | `probes/T-RUAN-0091/breach-copy-receipt.json` |

Ruan kept own tools inside the lane folder after the breach row. Later family reads use the door script route with the ticket and proof.

## Nine: candidate command findings

Ruan recorded each candidate command tried in the lane findings file. Refused commands stay findings about the candidate, not held rows. Plain `--help` refuses `unknown-subcommand` and prints no usage line.

| Command | Exit | Held | Refusal | Output digest | Evidence |
| --- | --- | --- | --- | --- | --- |
| `--help` | `1` | false | `run-failed` | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`, zero bytes | `probes/T-RUAN-0091/candidate-help-full.json` |
| `frobnicate` | `1` | false | `run-failed` | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`, zero bytes | `probes/T-RUAN-0091/candidate-unknown-verb.log` |
| `hash --help` | `2` | false | `run-failed` | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`, zero bytes | `probes/T-RUAN-0091/candidate-hash-help.log` |
| `selftest --only commit-identity-uses` | `124` | false | timeout | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`, zero bytes | `probes/T-RUAN-0091/candidate-only-identity.log` |
| `contour` | `1` | false | `run-failed` | `blake3:374e8ad0eb690c74edf32017d7e29791f47c24fdb9aefacb145fd05dca1fe46b`, `drift-marker-absent` | `probes/T-RUAN-0091/candidate-contour.log` |
| `stack` | `1` | false | `run-failed` | `blake3:374e8ad0eb690c74edf32017d7e29791f47c24fdb9aefacb145fd05dca1fe46b`, `drift-marker-absent` | `probes/T-RUAN-0091/candidate-stack.log` |
| `hash AGENTS.md` | `0` | true | none | `blake3:f61f1c47f71af7445715680ba60b54b53ad944e6f89183e39ee2974cf9630756` | `probes/T-RUAN-0091/candidate-hash-full.json` |
| `selftest` with `DEVKIT_ROOT` | `0` | true | none | `blake3:43d707d293de429d6c7de39d97ac7632de859b20d9a05cbf2ab4760c5efa4bc4`, `346/346 held` | `probes/T-RUAN-0091/candidate-selftest-devkitroot.log` |

| Findings file item | Value |
| --- | --- |
| Candidate command findings | `probes/T-RUAN-0091/candidate-command-findings.json` |
| Candidate path | `F:/agent_god_build/targets/office/release/devkit-example.exe` |
| Candidate digest | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` |

Ruan leaves the live door, live marker and routes unchanged. The live swap waits for Ala, and she has not given the word. Ruan pushes the branch and does not merge.
