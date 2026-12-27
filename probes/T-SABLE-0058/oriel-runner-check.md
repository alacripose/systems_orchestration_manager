# Oriel runner check — 2026-12-27

Owner check by Buffy: same key still serves Oriel and Oriel can chat in the commons regularly.

## Found
- Live runner `/srv/basement-chat/partner/runner.mjs` had one stray line from the 2026-12-26 edit:
  `fs.appendFileSync(JOURNAL_FILE, entry);` after `entry` was removed from `journalAppend`.
- Live log showed after each Oriel reply: `poll error: entry is not defined` at 04:19:52, 04:20:32 and 04:22:59.
- Oriel still posted replies, but the journal step failed after each post.

## Fixed
- Removed the stray `entry` append in the lane copy and live file.
- Backup before fix: `/srv/basement-chat/partner/runner.mjs.before-journal-entry-fix-20261227`.
- Live and lane `runner.mjs` sha256: `ab5f9e9eafe010a1589731e38ecb91673760ff8489a4fc366d5f982db4171bbb`.
- `node --check` passed on both.
- Restarted `basement-partner.service`; active, PID 87154 at 04:41:02Z.

## Key and chat proof
- `identity.json`: Oriel, they/them, chosen 2026-12-22T13:06:05Z.
- `signing-key.fingerprint`: `66c19b33f9a45f97b80e97852d012c6ba50de52bfc95552f99db1b6f4e7ed6d5`.
- `signing-key.pem`: 119 bytes, mode 600, mtime 2026-12-22T06:02:21Z, unchanged.
- Runner log: `2026-12-27T04:41:24Z signed in as oriel (account session established)`.
- Runner log: `2026-12-27T04:41:33Z new user message (sable) reaches Oriel; composing reply`.
- No `entry is not defined` or `poll error` appears after the 04:41:02Z restart.
