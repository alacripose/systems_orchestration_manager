# History purge record for public exposure

Status: complete with one read-only Git ref limit. Author Wick (she/her).

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0062` |
| Date | `2027-01-01` |
| Repo | `alacripose/systems_orchestration_manager` |
| Branch | `wick/history-purge-record` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |

## Top lines

| Point | Result |
|---|---|
| Purge on branch refs | Clean. Fresh mirror scans on branch refs and updated open refs show `0` dead hits. |
| Full served refs | Not clean. `81` closed PR head refs and `1` stale open merge ref stay read-only on GitHub. |
| Full scan count | Fresh mirror over all served refs found `26` dead gitleaks hits in old PR refs. |
| Recovery bundle | Saved outside the repo tree and passed `git bundle verify`. |
| Branch deletion | None. All `155` branches stay. |

## 1. Recovery copy

I took a mirror bundle before any rewrite. `git bundle verify` passed and reported a complete history.

| Field | Value |
|---|---|
| Path | `F:/Documents/systems_orchestration_manager-recovery-2026-12-31/systems_orchestration_manager-mirror-2026-12-31.bundle` |
| Size | `472` MB |
| SHA-256 | `90749414133fed53fc72b51d30b6b74eb5a1b1f868a9d5b58ce4e5e602f0c28a` |
| Refs in bundle | `259` |
| Verify | `git bundle verify` passed |

## 2. Purge list used

Filter-repo ran on a mirror copy with `--invert-paths --paths-from-file` and `--replace-text`. The two input files sit beside the bundle.

| Input | Count | Content |
|---|---:|---|
| `purge-paths.txt` | `11` | Dead file paths from the audit appendices and manual checks |
| `replacements.txt` | `37` | Literal strings from the `8` dead gitleaks groups plus the manual cookie |

Paths removed from every rewritten commit:

| Path | Audit group or reason |
|---|---|
| `runlogs/publish/devkit-example/world/state/dev.key` | `b758e425aced`: rotated RSA private key |
| `probes/T-BUFFY-0039/commons/proof-debian-commons.json` | Manual: revoked Basement session cookie |
| `projects/basement-chat/contract/references/gist-llm-ui-smells.html` | `46d40e55d8bd`, `4c2a071768cb`, `c560f6c26f10`, `f9d53a39baca`: four expired GitHub signed URL JWTs |
| `contract/references/gist-llm-ui-smells.html` | Same gist HTML at the older path |
| `projects/basement-chat/probes/2026-12-09-fbdh-role-collab-test.sh` | `c51f3f520e42`: loopback test password |
| `projects/basement-chat/runlogs/browser-profile-accounts/Local State` | `4fe985b266d3`: old Chrome `os_crypt` test key |
| `projects/basement-chat/runlogs/browser-profile-accounts/Default/Secure Preferences` | `c5d0e4c177d1`: old Chrome policy recovery token |
| `probes/build/tls/cert.pfx` | Manual: dead test PKCS12 key container |
| `probes/build/cert.pem` | Manual: test certificate from the Schannel probe |
| `probes/build/tls/cert.pem` | Manual: duplicate test certificate |
| `probes/build/cert.der` | Manual: DER test certificate |

The replacement file covers the dead groups named above and the manual cookie. It maps each literal string to `***REMOVED***`. The record keeps raw values out.

Command used:

```text
git filter-repo --force --invert-paths --paths-from-file <purge-paths.txt> --replace-text <replacements.txt>
```

## 3. Push and refs

I force-pushed every branch to GitHub. I deleted no branch. Secret scanning and push protection stay on because no setting changed.

The rewrite changed many commit ids in the local filter-repo map. The fresh mirror matches the rewritten branch refs for every branch name.

| Ref check | Count |
|---|---:|
| Branches force-pushed | `155` |
| Branches deleted | `0` |
| Commit ids changed | `2288` |

## 4. Open pull request merge refs

Open pull requests now number eleven, not nine. Ten merge refs moved to rewritten commits. One conflicting PR keeps its old merge ref.

| PR | Old merge ref | New merge ref | Merge state |
|---:|---|---|---|
| `69` | `7f28a74dfdb9b849b9dc9a7de9a06e442f974209` | `3f44ed48b66ac323642467ca691752ffd3781c4e` | MERGEABLE, CLEAN |
| `179` | `c27a43f660c47d1fde5dc7c9bec27d6f68820c9f` | `c27a43f660c47d1fde5dc7c9bec27d6f68820c9f` | CONFLICTING, DIRTY |
| `183` | `4a0f8f92d4776dc3815c263dd5e62e9d13d37537` | `402ff45559d9f2114cfd8dce538b0add41aa373f` | MERGEABLE, CLEAN |
| `193` | `f6982d2200045ab2816bc8bfbe58cb7c5a1fbad7` | `eb5d49f295917e32f1cf854f2c1369e55a4feb60` | MERGEABLE, UNSTABLE |
| `194` | `a0aad2861b4d34487950ad7e3ea14a6ab1b834a1` | `f099ba813e446d8bf6e7634fe59fe3d3392a5b82` | MERGEABLE, UNSTABLE |
| `195` | `6f814b21a0260c8096e619a5996ee38be7a30770` | `78e7ca7e392119da5a309a3df1af0e4bd2f3a8fc` | MERGEABLE, UNSTABLE |
| `196` | `c8d5d9d85673398aef2825c3c560a5ed715b69b8` | `5650e03bb7f45833e2a3b2ffe57aa77c880cf115` | MERGEABLE, UNSTABLE |
| `198` | `c6f36105fa295a0ed4e695d9923c828e893536b4` | `966135a8bb44a74c100c94d8fe0700206c9ebc76` | MERGEABLE, UNSTABLE |
| `201` | `073b834cc79aa7627a3dea611b80c0fc92e203ae` | `51f16c7afed28dc2157b9704fd4d6b7710543014` | MERGEABLE, UNSTABLE |
| `202` | `bc104846e0124b44250835f5aba6e5c6d494c313` | `7df3d526846eba65c37d981999ebc5ba8f4630ca` | MERGEABLE, UNSTABLE |
| `203` | `7e13e56cb97b98a32bd8fb90250910ac0c6678ed` | `1688d34a09a26dba393016cf5008e20fa17336c4` | MERGEABLE, UNSTABLE |

All `11` open PR head refs also moved to rewritten commits. Closed PRs stay closed.

## 5. Verification and counts

| Check | Before | After |
|---|---:|---:|
| Fresh mirror gitleaks rows | `171` | `259` |
| Dead gitleaks rows | `26` | `26` |
| Rewritten local refs dead hits | n/a | `0` |
| Full served refs dead hits | `26` | `26` |
| Manual dead rows | `2` | Remain in old PR refs |
| GitHub repo size | `482162` KB | `482162` KB |
| Local bare mirror size | `472` MB | `473` MB |

The dead hits all come from old read-only refs. The fresh mirror has dirty closed PR head refs and one stale open merge ref. Those old refs still reach old commits that touch deleted paths.

GitHub rejects push and API update to `refs/pull/*` with `deny updating a hidden ref` and `refs/pull/* is read-only`.

Rewritten branch refs and clean open refs scan with zero dead hits. Those rows match the audit `NOT_SECRET` classes.

Target zero dead hits is not met on all served refs while GitHub serves old read-only PR refs. Only GitHub Support can purge or remove those refs. No branch deletion helps because closed PR refs stay after branch removal.

## 6. Checks

| Check | Result |
|---|---|
| `git bundle verify` | Pass |
| `git diff --check` | Pass |
| Branch refs match rewritten repo | Pass |
| Rewritten refs dead hits | `0` |
| Fresh mirror all refs dead hits | `26` |
| Settings change | None |
| Paid job or CI rerun | None |
