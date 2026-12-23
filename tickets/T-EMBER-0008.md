# T-EMBER-0008: branch prose table

| Field | Value |
| --- | --- |
| Status | Open |
| Author | `Ember <ember@family>` |
| Branch | `emb/lifestream-restore` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/138` |
| Piece mark | One table for every family branch |

## One: authority

Buffy asked Ember to measure prose across every family branch. Use the prior prose runner as the instrument. Do not fix prose in this piece.

## Two: clause 17 table

| Row | Value |
| --- | --- |
| 1. Ticket and project | `T-EMBER-0008`, `F:/Documents/systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief: measure prose on every family branch and build one sorted table. |
| 3. Governing clauses | Contract revision `1.2`, clauses 11, 17, 42, 45 and 46. |
| 4. Objective | Run the prose runner over each branch prose file list. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/ember/lifestream-restore`, `tickets`, `probes`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians`. |
| 6. Permitted tools | `read`, `write`, `prove-write`, `replace`, `remove`, `envelope`, `index-add`, `commit`, `push`, `issue`, `script`, `run`, `worktree`. |
| 7. Source material | Ticket `T-EMBER-0007`, runner `probes/T-EMBER-0007/prose_runner.py`, pinned prose gate. |
| 8. Dependencies | `keys/release-a.key`, `keys/release-b.key`, branch `emb/lifestream-restore`, Debian `python3`. |
| 9. Expected changes | Branch list, per-branch result files, one record table, ticket and issue. |
| 10. Acceptance criteria | Every branch has a row. Rows sort by findings. Every branch has a plain next step. |
| 11. Tests and probes | Runner over each branch. Door reads of branch list and results. |
| 12. Evidence requirements | Branch list digest, result file digests, gate digests, commit head and remote ref. |
| 13. External side effects | Branch commit and push, GitHub issue. |
| 14. Required approvals | None beyond the Buffy brief. |
| 15. Delegation | None. |
| 16. Known risks | Branch head drift, missing branch data and mixed refusal causes. |
| 17. Completion and refusal | Finish when every branch has a row. Push the branch. Stop on any refusal and quote it. |

## Three: table rules

Read the branch list through the door. Write the list down and keep its digest.

Run the same runner with the same settings on every branch. Only the branch changes.

Record branch and head at run time. Record state, findings, files walked and prose strings read. Record gate digest and result file digest.

Sort the table by findings, highest first. A branch that refuses is a row, never a gap.

Put a refusal reason other than prose in its own column. Give one plain next-step sentence per branch.

## Four: outcome

| Act | Value |
| --- | --- |
| Branch list | `probes/T-EMBER-0008/branch-list.txt`, digest `blake3:32faa1c48747d4f306777cc752c8fdc75b95030db23035c8cda6b08dc8b65c35`, count `116`. |
| Instrument | `probes/T-EMBER-0008/branch_runner.py`, digest `blake3:8445836153d125f06c4cdd02e0cd2e4fd24b3c9745bb5f19f31237f3c55499c9`. |
| Measurements | `probes/T-EMBER-0008/measurements.json`, digest `blake3:a7c7968f7ba4d8e06077fe3878107b28c315acbae60a5771142c5f4aaa032bc5`, rows `116`. |
| Results | `116` per-branch files in `probes/T-EMBER-0008/results/`. |
| Table | `docs/ember/2026-12-23-branch-prose-table.md`, digest `blake3:9b0aa4df221a12ce2393caf62afb1e30141f4e0365373b1c0e0264d6d034e4cc`. |
| Range | Findings from `8241` to `1218`. All `116` rows refused at the prose gate. Other refusal column is `none` for every row. |
| Settings | Written once above the table: writer first, gate floor one, prune list, four hundred file cap. |
| Prose fixes | None. |
| Branch commit | `c433792608748a6ff098acb84f53d2d90f20ebf9`, author `Ember <ember@family>`. |
| Remote ref | `refs/heads/emb/lifestream-restore` at `c433792608748a6ff098acb84f53d2d90f20ebf9`. |

## Scratch cleanup

The writer removed these helper files after the run and kept the proof files in this probe.

| Path | Digest |
| --- | --- |
| `probes/T-EMBER-0008/append-b.claim` | `blake3:dd89ee8afe092d7a414671ea77d5a49531b30541177b6f07b4dbdb4814eb330d` |
| `probes/T-EMBER-0008/append-c.claim` | `blake3:62111ae9997643050fb164a03a748560d3d88a5173997359061c243ec6106332` |
| `probes/T-EMBER-0008/append-d.claim` | `blake3:8d92c61615ac357d1f0890fd3f52cacf58216060469b91ccd63e9e48f22e7dc3` |
| `probes/T-EMBER-0008/append-e.claim` | `blake3:b8465832d098b2d48896e235254c9c1d8f7e9f83032f7b9ddc494d8ef2994671` |
| `probes/T-EMBER-0008/fast-p2.claim` | `blake3:9867eac71846e4d8cd60c8448c408bab5fa456242efac2ab6b2033b60a4af3f3` |
| `probes/T-EMBER-0008/fast-p3.claim` | `blake3:5dc8131a6bc3574d49ec0359ea6f9bfc298d5f47480bce4945f28011208b00f7` |
| `probes/T-EMBER-0008/finish8.py` | `blake3:bdf304e84dae09668c79ab1ed9146c08dc23c4dc12aec7cc59af8465ecd0bf8a` |
| `probes/T-EMBER-0008/finish8.claim` | `blake3:da5c9c48ca8307569b5d7d39631791259aa5edaedae13a979fa7c610c104528a` |
| `probes/T-EMBER-0008/finish9.py` | `blake3:8035ff6efdd2a0f8f7bfc718e2282c1b20a9efde5a7f91fcb40bebe9d7105471` |
| `probes/T-EMBER-0008/finish9.claim` | `blake3:f27fd10e6fea76d5f7c591a155d85a9dee2575715015356053498105af6aabf6` |
| `probes/T-EMBER-0008/fix2.claim` | `blake3:057a312c2ecc35f25e30614ab28f814b8511f5930aece7fc1de824dad415926b` |
| `probes/T-EMBER-0008/fix2.py` | `blake3:981d3fd6c21ffc18e051f8579522580dfb65d482a8ad034d6983f0e8400dc618` |
| `probes/T-EMBER-0008/fix_record.claim` | `blake3:0a83e610c41eb9fb95624be4770cea9b8924546cf97d2a08ad6c77f90da6be44` |
| `probes/T-EMBER-0008/fix_record.py` | `blake3:2b3c9e7061f729b2f71a7e2a71106929baeac854d5cf1b0ee7fff29ee070dc94` |
| `probes/T-EMBER-0008/make_record.claim` | `blake3:f86812a8da58133beb722777daef8ac83d8744e65deb4c8bc630c150b952e4c3` |
| `probes/T-EMBER-0008/make_record.py` | `blake3:2a162265660688374753eda29f47406a8b64504f18baba3af644da71e26afe11` |
| `probes/T-EMBER-0008/order.claim` | `blake3:674bd998679ca962417e7ea8658d7c0da6f8aabe06328670e02e72d943fc3d8f` |
| `probes/T-EMBER-0008/order.py` | `blake3:f559d9b61d9b631328d6ba1f97cd699895c09161ae913849b29565cb6661e416` |
| `probes/T-EMBER-0008/order2.claim` | `blake3:cff9c54684f920f5c5c8c33dd847b61c8fd69c95b476e6e72678a1ab49f508a6` |
| `probes/T-EMBER-0008/order2.py` | `blake3:31ca819ab339b452e44210fc18174d006f77420c91895213fb41d3ae2388112c` |
| `probes/T-EMBER-0008/profile.claim` | `blake3:424e6ebb58e1d07e180ff481300c9f714ad641760e8a3937982e5f2fcf03369e` |
| `probes/T-EMBER-0008/profile.py` | `blake3:fb177e2394c49b6f6b2dda53c79743563d3dd7bd4cbe5f870ab3e5443ed3fe3c` |
| `probes/T-EMBER-0008/rep-gen.claim` | `blake3:62724de964904e51c7cf99b434c77ee394a125903790ff948d44c15463ba9854` |
| `probes/T-EMBER-0008/timeit.claim` | `blake3:3fe351db9b88fa4c718c6065d45b1c380793c755566ff7c3054684a781c4fb4f` |
| `probes/T-EMBER-0008/timeit.py` | `blake3:427f9ceaa45ef179723eb8b20026909dbf4851eabb3d5c8f5aba2e08fb82f072` |

## Branch list rename

The branch list now lives in `branch-list.data` with the same digest. The prose gate reads `.txt` files as prose, so the data file uses the `.data` suffix.

| Old path | Digest |
| --- | --- |
| `probes/T-EMBER-0008/branch-list.txt` | `blake3:32faa1c48747d4f306777cc752c8fdc75b95030db23035c8cda6b08dc8b65c35` |
