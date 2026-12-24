# T-RUAN-0049 record

## One: governing words

I read the contract, both AGENTS files and the language file through the door.

| Document | Bytes | Lines | Digest |
| --- | --- | --- | --- |
| Contract rev 1.2 | 85367 | 1966 | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS | read in full | read in full | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Worktree AGENTS | 55845 | 572 | `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| Language file | 2952 | 113 | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |

## Two: what changed

The door now owns a byte-exact `install` route.

The route reads raw bytes into `<target>.pending`. It hashes the pending file.

It renames the live target to `<target>.previous`. It renames the pending file into place.

| Refusal | Condition |
| --- | --- |
| `install-target-refused` | The target sits outside the release folder. |
| `install-source-digest-mismatch` | The expected digest differs before any touch. |
| `install-copy-mismatch` | The pending hash differs and the route removes the pending file. |
| `install-rename-refused` | A rename fails and the live door stays unchanged. |

The answer names the source digest and the installed digest. It names the previous path and the marker digest. It states whether a restore is available.

`read --raw` now refuses invalid UTF-8 with `read-binary-refused`. The refusal names `--encoding base64` as the honest route. A base64 answer states its decoded digest.

Changed files are `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/verbs.rs` and `orchestration-devkit/src/main.rs`.

## Three: selftest

| Selftest row | Result |
| --- | --- |
| `install-target-refused` | Held |
| `install-source-digest-mismatch` | Held |
| `install-copy-mismatch` | Held |
| `install-rename-refused` | Held |
| `install-happy-path` | Held |
| `install-rename-aside-leaves-running-door-working` | Held |
| `read-binary-refused` | Held |
| `read-base64-round-trip` | Held |

| Selftest count | Value |
| --- | --- |
| Total rows | 300 |
| Held rows | 289 |
| Pre-existing environment refusals | 11 |

| Evidence | Bytes | Digest |
| --- | --- | --- |
| `probes/T-RUAN-0049/evidence/t49-selftest.log` | 36513 | `blake3:ad634a42b0b6ea0ea6de2c840b88abac7f9a684a12b4cd1d2bf6b85e216dec1e` |

## Four: real checks

| Self install field | Value |
| --- | --- |
| Source digest | `blake3:e72538e646ee082fe26ba67e10e048ef6ba953853e29ee0585a8f5162406bf5b` |
| Installed digest | `blake3:e72538e646ee082fe26ba67e10e048ef6ba953853e29ee0585a8f5162406bf5b` |
| Previous path | `orchestration-devkit/target/release/devkit-example.exe.previous` |
| Marker digest | `blake3:e811df9f5ab7ffa1223689b5a371db27dc2d419e0858d201caf6a82d0a1944bd` |
| Restore available | true |
| Embedded drift check | held true |
| Live `drift --check` with `DEVKIT_MARKER` unset | held true |

| Fresh install field | Value |
| --- | --- |
| Source digest | `blake3:a478efad3c4bd03fad1d575d2b50f14de3563a16e9529f4c7abebcdfb77d64b4` |
| Installed digest | `blake3:a478efad3c4bd03fad1d575d2b50f14de3563a16e9529f4c7abebcdfb77d64b4` |
| Previous path | `orchestration-devkit/target/release/devkit-example.exe.previous` |
| Marker digest | `blake3:e811df9f5ab7ffa1223689b5a371db27dc2d419e0858d201caf6a82d0a1944bd` |
| Restore available | true |
| Embedded drift check | refused `drift-parent-changed` against the old parent marker |

The self install kept the digest unchanged. Drift held with `DEVKIT_MARKER` unset. The fresh build digest matched the installed digest.

| Evidence | Bytes | Digest |
| --- | --- | --- |
| `probes/T-RUAN-0049/evidence/t49-self-install.log` | 1501 | `blake3:59cb9b3118bc05d0eb81a6846712c9961d6709dcfd0190c07271b808eb084168` |
| `probes/T-RUAN-0049/evidence/t49-self-drift.log` | 579 | `blake3:e08a59c1c5b134ccbdbbc5437aa02d7a3d9ecf849dec2c1adae1de7667a88dd1` |
| `probes/T-RUAN-0049/evidence/t49-fresh-install.log` | 1217 | `blake3:d30272e5d1f38f5724054113d214ac1c341f1c2d0090bb08ff7c4c667797b2c9` |
| `probes/T-RUAN-0049/evidence/t49-candidate-marker.json` | 816 | `blake3:ec13dbbe08394ec33fe01f4ea02c4004aababcb90a919e5f121cba7aca3f86e9` |

The fresh answer text sits in `t49-fresh-install.log`. The self install answer text sits in `t49-self-install.log`.

## Five: landing

The family prose writers rewrote the ticket, record, gate copies and PR body.

The pinned gate runs through a foreground door stream. The stream log sits at `lives/ruan/build/t49-stream.log`.

I post one lifestream row through the door. The stream and ports stop after the gate. The branch commit, push and PR follow.

## Six: marker update and follow-up

I updated the official marker to the T49 door digest and parent commit `94762e4`. The marker digest is `blake3:ec13dbbe08394ec33fe01f4ea02c4004aababcb90a919e5f121cba7aca3f86e9`.

With `DEVKIT_MARKER` unset, the ticket read held true and `drift --check` held true. The marker update log sits in the follow-up table.

| Follow-up field | Value |
| --- | --- |
| Official marker digest | `blake3:ec13dbbe08394ec33fe01f4ea02c4004aababcb90a919e5f121cba7aca3f86e9` |
| Official marker bytes | 816 |
| Door digest | `blake3:a478efad3c4bd03fad1d575d2b50f14de3563a16e9529f4c7abebcdfb77d64b4` |
| Parent commit | `94762e401b5295a393dea30f086657b92030d6b2` |
| Unset ticket read | held true, 6996 bytes, `blake3:321729a2e1215fd8222cbd635352eb7111bc9222d1a118d6e18a3fe245ece7a8` |
| Unset drift check | held true |
| Pull request | `https://github.com/alacripose/systems_orchestration_manager/pull/157` |
| Marker update log | `probes/T-RUAN-0049/evidence/t49-marker-update.log` |
| Server stop ticket | `T-RUAN-0050` |
| Pending remove attempt | Fresh proof returned `receipt-not-this-delete`. The file stays. |

The committed marker snapshot is the pre-follow-up marker `blake3:ec13dbbe08394ec33fe01f4ea02c4004aababcb90a919e5f121cba7aca3f86e9`. The final live marker is `blake3:8b8eb045655bbeb5de1e50637af3c82f139d1140239e5c165cf6352db12da1b2`.

That final value lives in the PR body and the stream on purpose. A digest inside the tree it hashes is circular.
