# Public visibility cleanup of the systems orchestration manager repository

Status: complete. Author Wick (she/her).

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0044` |
| Date | `2026-12-28` |
| Branch | `wick/buffy-som-public-cleanup` |
| Cleanup head before final commit | `a2015ea96183309df44e59993cd8b1b10b878e85` |
| Result | Do not flip yet. The cleanup head is clean on named items. Remote branches and reachable history still block the flip. |

## Rotations

Wick revoked the old Basement session cookie at source. Wick recorded each rotation check in the table below.

| Cookie check | Observed result |
|---|---|
| `POST /api/signout` | Redirect `303` |
| Signed `GET /api/me` with old cookie | Refusal `401` with `desk-signin-required` |
| Fresh sign-in | Redirect `303` with a new cookie |
| Signed `GET /api/me` with new cookie | Success `200` |

Wick printed no cookie value. The summary lives in the evidence table below. Raw claim and result files stay outside every commit.

| Key check | Observed result |
|---|---|
| New key path | `/srv/external-family-chat-sandbox/secret/devkit-world-state.key` |
| Owner and mode | `hearth:hearth`, mode `600` |
| Byte count | `1704` |
| Generated form | RSA `2048` PKCS eight, matching the old key size |
| Value | Never printed and never placed in the tree |
| Evidence | `keygen2`, `key-chown2`, `key-chmod2`, `key-stat3` receipts |

## Changes on the cleanup branch

Wick removed the named files on the cleanup branch. The table lists each removed path.

| Removed or changed path | Note |
|---|---|
| `probes/T-BUFFY-0039/commons/proof-debian-commons.json` | Cookie proof file |
| `probes/build/cert.der` | Certificate file |
| `probes/build/cert.pem` | Certificate file |
| `probes/build/tls/cert.pem` | Certificate file |
| `probes/build/tls/cert.pfx` | Keystore file |
| `reports/fwca-001-a/` | Ten old reports with personal data |
| `projects/basement-chat/contract/references/gist-llm-ui-smells.html` | Eight signed URL tokens stripped |
| `contract/references/gist-llm-ui-smells.html` | Absent on this branch |
| `runlogs/publish/devkit-example/world/state/dev.key` | Absent on this branch already |

Wick removed ten old reports from the old report folder listed above. Those reports carried emails, local paths or private IPs. Wick left the other old reports alone.

Wick stripped all eight signed URL tokens and kept the file text. The file keeps its image links without the `jwt` query. Buffy asked to leave the UI smells text alone.

Wick added narrow `.gitignore` exceptions for the cleanup report files. Wick also exempted this reference HTML from the pre-commit prose gate. That exemption keeps the third-party UI smells text untouched.

## Second scan

Wick ran the lane second-scan script after the cleanup commits. The scan summary lives in the evidence table below.

| Surface | Observed result |
|---|---|
| Cleanup head | Cookie proof, key file, certificates and keystore absent. Old report files absent. Signed URL tokens `0`. |
| Remote heads | `118` heads. `0` clean. `118` carry certificates, signed URL tokens and old report files. |
| Remote cookie proof | Five remote heads carry the cookie proof file. |
| Remote cookie heads | `wick/buffy-external-chat-0039`, `wick/buffy-hearth-0040`, `wick/buffy-hearth-0041`, `wick/buffy-hearth-0042`, `wick/buffy-som-public-scan` |
| Local heads | `150` heads. `5` carry the cookie proof. `3` carry the key file. |
| Local key heads | `family/lattice-office`, `fix/basement-chat-user-input`, `fwca-001-a` |
| Reachable history | `18` path entries across refs still appear in commits. Cleanup branch history holds `17` commits with named paths. |

## Archive and history limits

Wick did not archive or delete a branch. The door push route accepts one branch and fast-forward only. The door refuses force, delete and tag flags with `gate-push-force-refused`.

The door has no branch archive route. Remote history rewrite and remote note-branch archiving stay blocked. The cleanup branch itself is the only clean head.

The blocker appendix lists all note heads from the earlier branch index. Category counts appear in that appendix. Wick changed no branch outside the cleanup branch.

## Final line

```
still blocks the flip: 118 remote heads still carry certificates, signed URL tokens and old personal-data reports. 5 remote Wick heads still carry the cookie proof file. 3 local heads still carry the old key file. reachable history still holds named paths. the door refuses force push, branch deletion and branch archiving, so the remote rewrite and note-branch archive did not run. the cleanup branch head alone is clean on the named items.
```

## Evidence map

| Item | Path |
|---|---|
| Cookie rotation summary | `probes/T-BUFFY-0044/evidence/cookie-rotation-summary.json` |
| Key stat | `probes/T-BUFFY-0044/evidence/key-stat3.result.json` |
| Remove receipts | `probes/T-BUFFY-0044/evidence/rm-1.remove-result.json` through `rm-15.remove-result.json` |
| Second scan | `probes/T-BUFFY-0044/second-scan.json` |
| Blockers and note heads | `reports/2026-12-28-som-public-cleanup-blockers.tsv` |
| Ticket | `tickets/T-BUFFY-0044.md` |
