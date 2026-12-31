# T-PAGES-0001: one page writer for the whole family

Status: open. Author Buffy, she and her. Wren, she and her, wrote the code.

## Owner instruction

```
Ala spoke this sentence: "I told you every projects needs to use the writers, I have a working popit app system with themes support in the settings app, and yet for some reason you treat the writer that made the basement chat pwa a seperate thing from the landing pages, when they are the same thing".
```

## Scope

The work lives in `projects/pages` inside the office. The office tree is the single home of the door source. The public door snapshot `alacripose/orchestration-devkit` carries the published writer source.

```
Ticket:       T-PAGES-0001
Branch:       buffy/one-page-writer
Pull request: https://github.com/alacripose/systems_orchestration_manager/pull/199
Contract:     rev 1.2 blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81
```

Rule of Three verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not."

## Owner decisions

```
1. Port the theme change and the lifestream fix into office orchestration-devkit/src.
2. Publish the proof pages now on the public door snapshot Pages site.
3. Keep one popit.civilian.name/1 row for buffy. Keep the collision record here.
4. Pin equals writer source digest plus pins file digest. No binary pin. No release tag.
5. Merge PR 199 after checks pass. Make the workflow run on that branch first.
```

## Writer pin

```
Writer source:  orchestration-devkit/src/page.rs
Source digest:  blake3:15810b06b7b0cce24fbfd10d5b577b1be29b1d9911b6d8d7ab089ef57db3393b
Proof pins:     projects/pages/proof/pages.pins.json
Pins digest:    blake3:6bc880ec800ffa2b406886f2fa74a646c9b5a5a89a8ec3bd41e0980a324e2fa9
Pin file:       projects/pages/writer-pin.json
Public writer:  alacripose/orchestration-devkit 14a5627b75e038b8c2886943fe5a067677aa20cc
```

## Collision record kept from the row file

```json
{"at":"2026-12-27T05:44:24Z","authority":"owner","code":"agent-name-registered","kind":"collision","owner_verbatim":"Open a Basement Chat account for me with the key buffy, my name Buffy, pronouns she/her or they/them, and a roster row in the devkit roster.","record":"logs/authority/2026-12-27-buffy-basement-name-row.jsonl","schema":"popit.family-collision/1","signatures":["fe24dddfdefdd2e0a3a5585b5e9769cba83ac20e92751157eabe2816d65498f0416310574ea38a2a0403297388db947a3cf4f8ef8df31435a5db68ca389c9507","00365c99b0ed1ea27c6255758f315ef06d223c5969c1ce6a039d944576d44e89cb122d8bc3bca9d3b437a84d7ceb1a7b246f6a8854c628c2133a16c0a607810c"],"signed_claim_digest":"ec84c0b5fbf10af0dbcbe18937a98b27818428ceeeee63965465801966e4344f","signers":["948e63587cc1458655d463ad81afd01bd4cdb36b82fd949935bd0bedeb41f0e6","accc01dd6f2a8abb4ae98b73609311aa7e39527c8c37866d75130944bfbdb591"],"state":"recorded","the_instruction_the_fixture_repeats":"The family roster names Buffy as an orchestrating civilian row, and Basement Chat uses the key buffy.","what_the_session_did":["Sable opened the Basement Chat account buffy for Buffy at Buffy request, set role orchestrating civilian, and added Buffy to orchestration-devkit/roster.json. Buffy is named Buffy, pronouns she and her, key buffy."]}
```

## Changes

The office source now holds the full live door source. It holds the theme change and the lifestream fix.

The page writer reads a `settings` object from pins. It emits theme attributes, theme roles and a theme switch. The switch stores the chosen theme.

The page walks skip links and junctions. A linked folder at the office root pointed at a whole drive. That link stalled the page selftest.

The roster identity `buffy` works again. The roster now carries `lifestream_tls`. The row file holds one `popit.civilian.name/1` row.

The drift marker now matches the office source. The `page` verb holds.

## Selftest page group

`SELFTEST_UNTIL=manifest selftest --only page` finished in seconds. It held 94 of 99 rows. Both theme rows held.

Every proof page held. Four rows refused. All four refused files sit in an untracked working copy under `projects/hero-retarget-workbench-family/landing/`.

That copy does not match its own pins. This ticket did not change that copy.

```
held      a-themed-page-is-emitted-from-its-settings  3375 bytes
held      two-settings-themes-render-two-different-pages  midnight and paper differ
held      every-family-page-on-disk-holds  44 page(s) audited, 0 refused
REFUSED   a-pinned-page-in-the-repo-holds  projects/hero-retarget-workbench-family/landing/index.html
REFUSED   a-pinned-page-in-the-repo-holds  projects/hero-retarget-workbench-family/landing/build.html
REFUSED   a-pinned-page-in-the-repo-holds  projects/hero-retarget-workbench-family/landing/status.html
REFUSED   a-pinned-page-in-the-repo-holds  projects/hero-retarget-workbench-family/landing/faq.html
REFUSED   every-pinned-page-in-the-repo-holds  33 page(s) through the door, 4 refused
```

## Devkit fault log

The `page` verb refused with `drift-parent-changed`. The marker parent was `728621b` and the head moved. The office marker now matches the office head.

The `page` verb holds. The door refused `buffy` through a hardcoded refusal in `lifestream.rs`. The roster entry also lacked `lifestream_tls`.

The code fixes both faults. A lifestream post and a collab post over TLS got reply frames signed by two distinct keys.

The desk refused TLS on later check-in attempts. It returned `lifestream-not-answering` each time. The work continued.
