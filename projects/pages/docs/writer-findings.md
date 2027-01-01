# Writer findings

The page writer that built the Basement Chat PWA is the door page verb. The renderer sits in `orchestration-devkit/src/page.rs`. The Basement Chat pins sit in `projects/basement-chat/web/index.pins.json`.

The Basement Chat pins emit the main chat page and three account pages. The account pages are sign in, sign up and reset. The page writer checks the contour contract on every page.

The popit app system and the Settings app themes live in `F:/Documents/popit-shell`. The Settings package holds theme, frame, material, motion, dpi and colour roles. The shared theme sheet is `ui/contour-theme.css`.

The door writer now reads a `settings` object from pins. It emits the Settings package window for themed pages.

The window has the frame, title bar, sections and rows. It emits the theme attributes and the theme roles. It emits a theme switch on every themed page.

The switch stores the chosen theme in the browser.

Two older landing writers remain as copies. The popit-shell landing tools render their own HTML. The deadlock-classic landing tool renders full page HTML from Python.

Neither writer is the door writer.

The DMF checkout has no `forge/page_content.py` file. Its `landing/` folder holds only a hand-written page. That page is a bare copy, not a writer.

```
| Writer                | Where                                       | Verdict              |
|-----------------------|---------------------------------------------|----------------------|
| Door page verb        | orchestration-devkit/src/page.rs            | the one writer       |
| Popit Settings system | F:/Documents/popit-shell                    | theme layer          |
| Popit landing tools   | F:/Documents/popit-shell/tools/landing*.py  | older copy           |
| Classic landing tool  | F:/Documents/deadlock-classic/tools/landing.py | project copy      |
| DMF page_content.py   | absent in the DMF checkout                  | absent               |
```

## Target path

The door page verb emits every family page. A repo records one pin. The pin holds the writer source digest and the pins digest.

CI fetches that exact writer revision and emits every page from pins. CI checks each page and audits the contour. CI then publishes the emitted bytes.

`projects/pages/docs/pinned-path.md` holds the steps and the proving pages.
