# OPENLOCK-OWNER-1140: SPEC — 2/10

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `OPENLOCK-OWNER-1140`, `C:\Users\ala\Documents\openlock` |
| 2. Owner instruction | the row `OPENLOCK-OWNER-1140` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `openlock-498018e2-5cb9-4a2f-bf0b-dd9fad67b4d5`, thread `111fa590-6774-434e-9216-86eb2594d4b7`, turn `seq 881`, at `2026-10-30T03:53:57Z` |

## The owner turn, in full

```
SPEC — 2/10
The work is a competent fix for tickets #9/#10/#11, not the mission. Of the requested deliverables, only the layout arbitration is present; the rest are absent or untouched.

Dragging, resizing, and wrong glyphs are not patched. The drag path still aborts when no cursor API answers: pollPointerDrag calls endPointerDrag(false) when cursorPoint() returns null. Resizing a panel window still cannot change height independently (openlock_shell.js:4600-4606). Glyphs are still the Unicode −, □, ×, ▣ baked into a Radiance font (openlock_shell.js:3810-3820; CSS declares font-family: "Radiance" at openlock_shell.css:676-677), despite the adjacent comment claiming Arial Unicode coverage. This is the first requested patch and it is not done.

The baselines package was not extended for game windows or cells. patches/openlock.baselines.shspec still contains only settings, hero bases, and conversion records. There is no window/cell record, no reader, no mount-v2 delivery path, and no tie to deadlock.windows or package.cells. The new pre-shell rects live only in memory (OpenlockLayoutPass records), and layoutSnapshot() writes frame geometry only, not a baseline/cell package (openlock_shell.js:7047-7085). The user’s clarification about baselines as the package interface for game windows/cells is not represented.

Axis envelopes/proof-of-work and civilians are entirely absent, and there is no commit or Mantis run. git status still shows 13 modified files and one untracked module; HEAD is 53c1d94. The live client is explicitly not this build: parity reports the installed VPK as 53c1d94+, source digest ac3d8403… against current 409455b8…, with three other shell trees drifting. That directly contradicts “verified on the live release game client.”

Unrequested additions are also present and should be split out or deleted: the 123-line rewrite of openlock_boot_csdk10.js, the install/parity changes in install.ps1 and launch.ps1, and the four form files removing .Toast radius. The install/launch comments now describe the live client as a reading rather than a prerequisite, which weakens the verification the mission asks for.

DESIGN — 4/10
The new openlock_layout.js is the right seed: it has a real boundary, tests, and no Panorama references. The problem is that the shell did not actually hand over ownership.

openlock_shell.js is the owner of everything. At roughly 7,500 lines it owns live HUD sampling, frame creation, panel transforms, context menus, taskbar, dashboard, profiles, and now layout integration. applyPanelRect alone combines live-panel remeasurement, user geometry, layout clamping, chrome placement, and clipping. Three representations of position coexist: g, placed, and record.shiftY; dispY is g.y + shiftY while dispX is placed.x. That is exactly the condition that produces frame drift when one source updates and the others do not.

The package readers are duplicated and the baseline format has no reader. tools/gen_shell_data.py and ShellPackage.cs separately parse package.shspec, package.cells, frames, and deadlock.windows. Adding window/cell baseline records would create a third or fourth parser instead of one owner. That is how the package suite loses its spine.

The CSDK10 boot rewrite is a second mount path with no harness. openlock_boot_csdk10.js now claims the layout root and cleans up with DeleteAsync/attribute resets, but none of the three fake-tree harnesses exercise it. It is production code changing where the shell lives, verified only by syntax.

CORRECTNESS — 3/10
The fake-tree checks pass; the real surface does not.

Frame drift is reproduced by inspection and by the user’s report. applyPanelRect re-samples the live panel every 500 ms and can replace b.natural and b.content. Even for a g.userSet window, the frame is then recomputed from content and dispX/dispY, so a panel resize or HUD reflow moves the chrome relative to the window. The screenshot shows frames no longer aligned with their content. This is the most serious live defect.

The live install is not current. parity_check.py --install D:\SteamLibrary\steamapps\common\Deadlock --json returns state: FAIL, live cell absent, and the digest mismatch above. “Verified on the live release game client” is not true. Removing --require-live from the launch/install path makes it easier to report a tools install as complete without the player client, which is the opposite of the requested verification.

The layout pass reserves only the top edge. The pass supports all four insets (openlock_layout.js:79-82), but the only caller configures { top: SHELL_TOP_DP } (openlock_shell.js:107). Any taskbar, strip, or docked shell element on the bottom/left/right is still allowed to draw over the game’s UI. The acceptance asked for “the edge space the shell occupies,” not just the top bar.

The narrow-control harness checks hittest !== false but never checks the actual 8 px geometry or pointer reachability in a real client; the context-menu harness is good, but it is a fake cursor path.

QUALITY — 4/10
451 inserted lines for two small chrome fixes. The context-menu/narrow CSS changes are reasonable; the install rewrite, boot rewrite, parity change, and theme-form edits are unrelated and inflate the diff. The two chrome fixes alone could be much smaller.

Duplicated placement arithmetic. layoutPlace() already returns placed.x/y/dx/dy; the shell then keeps record.targetShiftY, record.shiftY, a shift tween, and recomputes dispX/dispY. One placement result consumed once by both the frame and panel would remove most of that.

The regression harnesses are not in the repository. layout-arbitration-test.js, chrome-test.js, and dashboard-test.js live under .scratch/ and are not tracked. The static checker guards some strings, but the four meaningful fake-tree checks are local-only, so a future change can regress them without CI noticing. Also, tools/gen_shell_data.py:887-905 treats any first argument as a package directory: running --help regenerates openlock_shell_data.js with zero windows. I restored that file, but the tool has no argument contract.

The single most valuable next pass
Make geometry a single-owner pass and stop the live frame drift before adding any more features. Have one layout result produce both the panel transform and the frame rect, forbid periodic re-sampling from moving a user-placed frame, reserve every edge the shell occupies, and then re-run parity against the D-drive client. Until frames stop moving, drag/resize tests, layout saves, and cell theming are all measuring a moving target.

If you want to continue from this audit, the next three useful passes are:You’re right; I treated axis as an absent feature instead of the framework that should own the package claims. That changes the diagnosis.

The current tools/axis_witness.py is only the civilian code-witness slice, not the full ratchet. Its SUBJECTS table starts at line 42 with nine code files (launch.ps1, install.ps1, the shell script, generated data, the click checker, itself, and parity). build_cells gives each one a syntax/readability predicate and a digest. It does not name a package, a window, a cell, a baseline, a ticket, a landing-page claim, an envelope, or a proof-of-work record.

That is why it cannot ratchet the package suite. In shploingus-clean, axis is the full module: claim, coverage, ladder, matrix, security, civilians, and verify. Its civilian LadderReading already owns the distinction this project needs — held (witness readable and carries the token), absent (readable and says it does not), refusal (unreadable). Our tool borrows that vocabulary but not the package framework.

For Openlock, the ratchet needs a package registry joining:

package identity and kind: shell/alpha-shell/package.shspec, deadlock.windows, package.cells, patches/openlock.baselines.shspec;
declared capability: windows, cells, baselines, layout profiles, delivered XML;
public claim: the matching landing-page card or README promise, including “player release”, “saved layouts load automatically”, and “every window and control is declared in the package”;
ticket: the GitHub issue or local ticket that authorized the claim;
witness file and predicate: the code or declaration that makes the claim true;
envelope/proof-of-work: digest, authority, and the record that the package was signed or accepted;
state and grade: held, absent, or refusal; A–D, never a percentage.
The current gaps are concrete:

landing/index.html says the shell frames live panels, mounts XML windows, has player-grade saved layouts, and ships a verified archive. axis_witness.py does not witness that page or landing/tools/addons.json; it only syntax-checks a few implementation files.
shell/alpha-shell/package.shspec, deadlock.windows, package.cells, and patches/openlock.baselines.shspec are not subjects at all. The baselines package still has no window/cell records, so there is nothing to ratchet for game windows or cells.
Tickets #7–#11 are not fields in the witness record. The record cannot say which promise or defect a cell answers.
There is no envelope or proof-of-work path, so signed-package security is not integrated.
The civilian Need / Selection / verify_task semantics are not connected to bot or worker selection in this project.
If I re-grade with axis as the spine, SPEC stays 2 — it still is not implemented — but DESIGN should drop from 4 to 3, because the package framework has no witness owner; it is still a set of readers and a prose landing page. CORRECTNESS stays 3 and QUALITY 4.

The next pass should not be another UI fix. It should be the package-axis registry: one table that joins package rows, tickets, landing claims, witnesses, and envelope/PoW state, with held / absent / refusal outcomes. The first slice can be a package witness table plus a landing-claim join; the full Rust axis port and bot civilians come after that, not before it.
create tickets for this before continuing
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
