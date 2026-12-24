# T-RUAN-0056 routes fetch record

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0056` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0056-routes-fetch` |
| Worktree | `lives/ruan/t-ruan-0056-routes-fetch` |
| Date | `2026-12-24` |
| Ticket digest | `blake3:a224ca0db752074de37de34f88747b40049f1e13ec8c7846f8b9f4d15fcb29a7` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Register digest | `blake3:5c4f59ed40a25050d47d3fed151148dcf4b16a592c1e6fc4d7922fb5eeeb1fde` |

## One: outcome

The follow-up branch carries the routes fetch register. The register holds the `blood-0.0.22-windows` route from the previous Blood ticket.

No new download ran in this follow-up. The route row stays as fetch evidence for the completed Blood piece.

## Two: register rows

| Item | Value |
| --- | --- |
| File | `orchestration-devkit/routes.json` |
| Bytes | `1450` |
| Digest | `blake3:5c4f59ed40a25050d47d3fed151148dcf4b16a592c1e6fc4d7922fb5eeeb1fde` |
| Schema | `popit.devkit-routes/1` |
| Routes | `adb-mako`, `blood-0.0.22-windows` |
| Fetch host | `github.com` |
| Fetch URL | `https://github.com/anomalyco/blood/releases/download/v0.0.22/blood-0.0.22-windows-x86_64.zip` |
| Archive SHA-256 | `52292dd17861f8f33edab7b8f395e52487d184c5da01c6e2392d2cb2132cfbff` |
| Unpack program | `C:/Windows/System32/tar.exe` |
| Unpack destination | `probes/T-RUAN-0054/build/blood` |
| Owning ticket | `T-RUAN-0054` |
| Ticket gate | Pass. Zero findings. `101` prose strings. |
| Breach rows owed | None this turn. |
