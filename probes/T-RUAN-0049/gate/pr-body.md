# T-RUAN-0049 install route

The door now owns a byte-exact `install` route.

The route hashes the source and copies raw bytes to a pending file. It renames the live target aside and renames the pending file into place.

Refusals cover a bad target, a digest mismatch, a copy mismatch and a refused rename.

`read --raw` refuses invalid UTF-8 with `read-binary-refused` and names `--encoding base64`. A base64 answer states its decoded digest.

The selftest holds eight new rows. Real checks cover a self install and a fresh small-profile build install.

| Check | Result |
| --- | --- |
| Self install digest | `blake3:e72538e646ee082fe26ba67e10e048ef6ba953853e29ee0585a8f5162406bf5b` |
| Fresh install digest | `blake3:a478efad3c4bd03fad1d575d2b50f14de3563a16e9529f4c7abebcdfb77d64b4` |
| Selftest log | `probes/T-RUAN-0049/evidence/t49-selftest.log` |
| Self install log | `probes/T-RUAN-0049/evidence/t49-self-install.log` |
| Fresh install log | `probes/T-RUAN-0049/evidence/t49-fresh-install.log` |
| Record | `probes/T-RUAN-0049/record.md` |
| Follow-up | Official marker update, unset checks and `T-RUAN-0050` recorded in the ticket and record. |
