# T-PAGES-0002: Settings package window as the page writer base look

Status: open. Author Celandine, she and her.

GitHub issue: https://github.com/alacripose/systems_orchestration_manager/issues/200

## Scope

The work lives in `projects/pages`. The writer source lives in `orchestration-devkit/src/page.rs`.

```
Ticket:   T-PAGES-0002
Branch:   celandine/settings-window-base
Contract: rev 1.2 blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81
```

## Owner instruction

The Settings package window is the writer base look. Every family page comes from that same set of parts.

The sources are `popit-shell/settings_package.py`, `ui/toast.html`, `ui/toast.css` and `ui/contour-theme.css`. The writer must emit a Settings-style surface with sections and rows. The theme switch must keep working for midnight, paper and dawn.

## Changes

The writer now emits the Settings window for themed pages. The window carries the frame attribute, the title bar, the Settings panel, its section heads and its rows.

The theme palettes now carry the full Settings role variables. The theme switch updates the current theme label and stores the choice.

The writer walks skip the retired `projects/hero-retarget-workbench-family/landing` copy. That copy stays untouched.

The default branch carried a merge-damaged `orchestration-devkit/src/main.rs`. The door restored the fixed copy so the writer builds.

## Proof

The proof pages live in `projects/pages/proof/site/`. The proof pins live in `projects/pages/proof/pages.pins.json`.

```
Writer source:  orchestration-devkit/src/page.rs
Source digest:  blake3:43f6430576e74e3d736aed5998db3a586350a1292a5fa1a0fa40aa4f55e7a974
Pins digest:    blake3:efe1dd34ddf954eaa95123db4b8ee8c1b8e43c833da0a40714d5cdd140374fdb
```

The selftest page group holds all rows. Each proof page passes `page --check`.

Public proof: https://alacripose.github.io/orchestration-devkit/

Browser proof on the landing page shows the Settings window frame, title bar, sections and rows. The theme switch cycles midnight, paper and dawn. It stores the choice and updates the label. The contour audit stays held. The page scrolls to the lower sections.
