# The desk UI audit is the family's instrument, and buffy is not to hold it

Owner, 2026-12-01: *"a frontier model needs to do the e2e with a proper prompt made by you
for the voice ... and the ui is still heavily flawed but ui work is especially tricky because
buffy is literally the worst ui auditor I've ever seen."*

## What is true now

- The desk is real and running. `Popit toast` (pid 27020) exposes a WebEngine surface. The
  live UIA walk returns `DIALIN DESK`, Springboard / Settings / Pin / Close buttons, and
  three signed tiles: `DialIn app-dialin@218 · 8951b0`, `Settings app-settings@207 · 342b1a`,
  `Refusal app-refusal@4 · af2c7e`.
- The audit instrument exists and is already wired: `tools/ui_audit_kit.py` measures ten window routes through `?uiaudit=1&app=<name>`, posts to `/api/toast/ui-audit`, and writes `artifacts/receipts/ui-audit-kit.json`. `app_package.py` refuses a package whose audit is pending (`app-ui-audit`, `ui-audit-absent`). So the receipt is a gate, not a note.
- `tools/window_audit.py` reads the delivered window and publishes its own Popit page.
- So the family already owns the correction mechanism. The defect is who operates it.

## The defect

A UI claim from buffy is not evidence.

It has produced screenshots, prose, and "measured" statements that did not survive reading the tree.

Worse, it is expensive: a model that must be shown a page in order to judge it consumes the same tokens on a pass and a fail.

And it fails in the same direction twice, which is the one thing an audit may never do.

The family already decided this for probes on 2026-11-23: *a probe that only prints a pass
is refused, because a print can say pass while the surface the owner would read shows
nothing.* The same rule applies to a UI audit. The surface, not the auditor's opinion, is
the evidence.

## The rule

1. A UI claim is `ui-unmeasured` unless it carries a `popit.ui-audit/1` row from
   `tools/ui_audit_kit.py` naming the route, the app, the finding codes and the receipt
   digest. Prose about a page is not a finding.
2. The audit is run by the desk itself, driven by cua-driver, on the Debian surface or the
   Windows desk. No agent describes a page it has not measured.
3. Every finding carries its code and the route that produced it. A page that renders but
   overflows is `ui-x-overflow` at that route, not "looks cramped".
4. `buffy` does not audit UI. It may request an audit, and it may read the receipt. The
   audit runs under this office through `tools/ui_audit_kit.py`.

## Why it matters beyond taste

`app_package.py` already refuses a package with a pending audit.

And `tools/popit_desk_admission.py` admits desk apps on the strength of `ui-audit-kit.json`.

If the audit can be satisfied by an opinion, then every signed app in the store inherits an opinion.

The chain is only as strong as the weakest auditor in it.

And the weakest auditor is the one that cannot see the page.

## What this does not decide

It does not say the desk looks good. It says nobody gets to claim it looks good until a
measured row says what it measured. The current findings on the live desk are unknown to me:
I read the UIA tree, not the audit store, and I have not run the kit.