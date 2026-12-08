//! **The page door: an app's HTML is emitted from pins, never authored by hand.**
//!
//! A hand-written page is the collision the owner named on 2026-12-08: it carried no family contour, no
//! control sheet and no pinned surface, and nobody could tell a rendered page from a typed one. So the
//! page is a value here: the pins name the title, the styles, the actions and the prose, and this module
//! emits the document. `--check` proves ownership — it regenerates in memory, and a file on disk that is
//! not these bytes is refused as `page-not-generated` instead of being silently overwritten. A missing
//! file is generated, which is what makes "delete it and build again" a byte-identical act.

use std::fs;
use std::path::Path;

pub struct PageResult {
    pub held: bool,
    pub refusal: Option<String>,
    pub path: String,
    pub bytes: usize,
    pub digest: String,
    pub state: String,
}

fn esc(text: &str) -> String {
    let mut out = String::with_capacity(text.len() + 8);
    for ch in text.chars() {
        match ch {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '"' => out.push_str("&quot;"),
            '\'' => out.push_str("&#39;"),
            other => out.push(other),
        }
    }
    out
}

fn text_of(value: &serde_json::Value, key: &str) -> String {
    value.get(key).and_then(|v| v.as_str()).unwrap_or("").to_string()
}

fn strings_of(value: &serde_json::Value, key: &str) -> Vec<String> {
    value
        .get(key)
        .and_then(|v| v.as_array())
        .map(|rows| rows.iter().filter_map(|r| r.as_str()).map(str::to_string).collect())
        .unwrap_or_default()
}

fn action(value: &serde_json::Value) -> String {
    let label = esc(&text_of(value, "label"));
    let href = esc(&text_of(value, "href"));
    let mut attrs = String::from("class=\"popit-button surface\" data-contour=\"card\"");
    if let Some(download) = value.get("download").and_then(|v| v.as_str()) {
        attrs.push_str(&format!(" download=\"{}\"", esc(download)));
    }
    format!("<a {attrs} href=\"{href}\"><span>{label}</span></a>")
}

fn block(value: &serde_json::Value) -> Result<String, String> {
    let kind = text_of(value, "type");
    Ok(match kind.as_str() {
        "paragraph" => format!("    <p>{}</p>", esc(&text_of(value, "text"))),
        "heading" => format!("    <h2>{}</h2>", esc(&text_of(value, "text"))),
        "fine" => format!("    <p class=\"fine\">{}</p>", esc(&text_of(value, "text"))),
        "actions" => {
            let mut out = String::from("    <div class=\"act\">\n");
            if let Some(items) = value.get("items").and_then(|v| v.as_array()) {
                for item in items {
                    out.push_str(&format!("      {}\n", action(item)));
                }
            }
            out.push_str("    </div>");
            out
        }
        "identity" => {
            let ids = strings_of(value, "ids");
            let mut out = format!(
                "    <article class=\"msg surface\" data-contour=\"card\">\n      <div class=\"body\"><strong>{}</strong></div>\n",
                esc(&text_of(value, "heading"))
            );
            for id in ids {
                let shown = {
                    let (id, fallback) = id.split_once('=').unwrap_or((id.as_str(), ""));
                    (id.to_string(), fallback.to_string())
                };
                out.push_str(&format!(
                    "      <span id=\"{}\" class=\"ident\">{}</span>\n",
                    esc(&shown.0),
                    esc(if shown.1.is_empty() { &shown.0 } else { &shown.1 })
                ));
            }
            out.push_str("    </article>");
            out
        }
        "steps" => {
            let mut out = format!("    <h2>{}</h2>\n    <ol>\n", esc(&text_of(value, "heading")));
            for item in strings_of(value, "items") {
                out.push_str(&format!("      <li>{}</li>\n", item));
            }
            out.push_str("    </ol>");
            out
        }
        "chat-log" => "  <main id=\"log\" class=\"log\" aria-live=\"polite\"></main>".to_string(),
        // A code surface: a path with read and save, an editor, a command with run, and the output line. It is a
        // block so a page that needs one is still rendered from its pins rather than edited by hand afterwards.
        "code-panel" => [
            "  <section id=\"code\" class=\"code\" hidden aria-label=\"Code mode\">",
            "    <div class=\"code-row\">",
            "      <div class=\"field surface\" data-contour=\"card\"><input id=\"code-path\" class=\"mono\" type=\"text\" placeholder=\"/srv/basement-chat/data/note.txt\" aria-label=\"File path\" autocomplete=\"off\" spellcheck=\"false\"></div>",
            "      <button id=\"code-read\" class=\"ghost popit-button surface\" data-contour=\"card\" type=\"button\">Read</button>",
            "      <button id=\"code-save\" class=\"ghost popit-button surface\" data-contour=\"card\" type=\"button\">Save</button>",
            "    </div>",
            "    <div class=\"field surface\" data-contour=\"card\"><textarea id=\"code-text\" class=\"mono\" rows=\"10\" spellcheck=\"false\" aria-label=\"File contents\"></textarea></div>",
            "    <div class=\"code-row\">",
            "      <div class=\"field surface\" data-contour=\"card\"><input id=\"code-command\" class=\"mono\" type=\"text\" placeholder=\"hostname\" aria-label=\"Command\" autocomplete=\"off\" spellcheck=\"false\"></div>",
            "      <button id=\"code-run\" class=\"ghost popit-button surface\" data-contour=\"card\" type=\"button\">Run</button>",
            "    </div>",
            "    <pre id=\"code-out\" class=\"code-out mono\" aria-live=\"polite\"></pre>",
            "  </section>",
        ]
        .join("\n"),
        "attachment" => [
            "  <div id=\"attachment\" class=\"attachment\" hidden>",
            "    <div class=\"shot surface\" data-contour=\"card\"><img id=\"attachment-img\" alt=\"The picture you attached\"></div>",
            "    <button id=\"attachment-drop\" class=\"ghost popit-button surface\" data-contour=\"card\" type=\"button\">Remove</button>",
            "  </div>",
        ]
        .join("\n"),
        "composer" => format!(
            concat!(
                "  <form id=\"composer\" class=\"composer surface\" data-contour=\"card\" autocomplete=\"off\">\n",
                "    <label class=\"attach surface\" data-contour=\"card\" title=\"Attach a picture\" aria-label=\"Attach a picture\">\n",
                "      <input id=\"file\" type=\"file\" accept=\"image/*\">\n",
                "      <span aria-hidden=\"true\">+</span>\n",
                "    </label>\n",
                "    <div class=\"field surface\" data-contour=\"card\">\n",
                "      <textarea id=\"text\" rows=\"1\" placeholder=\"{}\" enterkeyhint=\"send\"\n",
                "                aria-label=\"{}\"></textarea>\n",
                "    </div>\n",
                "    <button id=\"send\" class=\"popit-button surface\" data-contour=\"card\" type=\"submit\" aria-label=\"{}\">{}</button>\n",
                "  </form>\n",
                // The waiting line: the one thing that moves while a reply is in flight. It is markup the door
                // renders, not something a page author adds by hand.
                // The waiting mark is the one surface that carries no contour, and on purpose: the contour
                // material fills whatever it is attached to, so a contoured spinner paints as a solid block and
                // stops reading as movement. It is decorative and aria-hidden, so no role is lost by its absence.
                "  <p id=\"busy\" class=\"busy\" role=\"status\" aria-live=\"polite\" hidden><span class=\"busy-square\" data-contour-exempt=\"true\" aria-hidden=\"true\"></span>waiting for the model</p>"
            ),
            esc(&text_of(value, "placeholder")),
            esc(&text_of(value, "label")),
            esc(&text_of(value, "label")),
            esc(&text_of(value, "send"))
        ),
        "footer" => {
            let mut out = String::from("  <footer class=\"foot\">\n");
            if let Some(spans) = value.get("spans").and_then(|v| v.as_array()) {
                for span in spans {
                    out.push_str(&format!(
                        "    <span id=\"{}\" class=\"{}\" title=\"{}\">{}</span>\n",
                        esc(&text_of(span, "id")),
                        esc(&text_of(span, "class")),
                        esc(&text_of(span, "title")),
                        esc(&text_of(span, "text"))
                    ));
                }
            }
            if let Some(links) = value.get("links").and_then(|v| v.as_array()) {
                for link in links {
                    out.push_str(&format!(
                        "    <a class=\"{}\" href=\"{}\" title=\"{}\">{}</a>\n",
                        esc(&text_of(link, "class")),
                        esc(&text_of(link, "href")),
                        esc(&text_of(link, "title")),
                        esc(&text_of(link, "label"))
                    ));
                }
            }
            out.push_str("  </footer>");
            out
        }
        "noscript" => format!(
            "    <noscript>\n      {}\n    </noscript>",
            esc(&text_of(value, "text"))
        ),
        other => return Err(format!("page-block-unknown: {other}")),
    })
}

fn head(pins: &serde_json::Value) -> String {
    let mut out = String::from("<!doctype html>\n<html lang=\"en\">\n<head>\n");
    out.push_str("  <meta charset=\"utf-8\">\n");
    out.push_str("  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n");
    let theme = text_of(pins, "theme");
    if !theme.is_empty() {
        out.push_str(&format!("  <meta name=\"theme-color\" content=\"{}\">\n", esc(&theme)));
    }
    if let Some(metas) = pins.get("meta").and_then(|v| v.as_array()) {
        for meta in metas {
            out.push_str(&format!(
                "  <meta name=\"{}\" content=\"{}\">\n",
                esc(&text_of(meta, "name")),
                esc(&text_of(meta, "content"))
            ));
        }
    }
    out.push_str(&format!("  <title>{}</title>\n", esc(&text_of(pins, "title"))));
    if let Some(links) = pins.get("links").and_then(|v| v.as_array()) {
        for link in links {
            let mut line = format!(
                "  <link rel=\"{}\" href=\"{}\"",
                esc(&text_of(link, "rel")),
                esc(&text_of(link, "href"))
            );
            let kind = text_of(link, "type");
            if !kind.is_empty() {
                line.push_str(&format!(" type=\"{}\"", esc(&kind)));
            }
            line.push_str(">\n");
            out.push_str(&line);
        }
    }
    for style in strings_of(pins, "styles") {
        out.push_str(&format!("  <link rel=\"stylesheet\" href=\"./{}\">\n", esc(&style)));
    }
    out.push_str("</head>\n<body>\n");
    out
}

// **No page is admitted without the contour.** A painted element that carries no contour is a rectangle
// standing in for a family surface, which is the collision the owner named on 2026-12-08: the door used to
// check only that the page came from its pins, so a page of rectangles passed every gate it had.
// The contour runtime is either the family boot module or an inline module that loads the drawing and fills it.
// What the door requires is that the runtime actually runs, not the filename a writer happened to choose: the
// landing writer emits its own module, and a page that imports the engine without filling anything is still
// refused, so this widens who may pass, never what passing means.
fn runs_contour(html: &str) -> bool {
    if html.contains("contour-boot.js") {
        return true;
    }
    html.contains("contour.js") && html.contains("fillContours(")
}

fn contour_contract(html: &str) -> Result<(), String> {
    if !html.contains("controls.css") {
        return Err("page-contour-absent: the page does not link the family control sheet".into());
    }
    if !runs_contour(html) {
        return Err("page-contour-absent: the page does not run the contour runtime".into());
    }
    if !html.contains("data-contour=\"") {
        return Err("page-contour-absent: no surface carries the family contour".into());
    }
    for raw in html.split('<').skip(1) {
        let Some(end) = raw.find('>') else { continue };
        let tag = &raw[..end];
        let Some(class_at) = tag.find("class=\"") else { continue };
        let start = class_at + 7;
        let stop = tag[start..].find('"').map(|at| start + at).unwrap_or(tag.len());
        let class = &tag[start..stop];
        let family = class
            .split_whitespace()
            .any(|name| name == "surface" || name == "popit-button");
        if family && !tag.contains("data-contour=\"") {
            let element = tag.split_whitespace().next().unwrap_or("");
            return Err(format!(
                "page-surface-without-contour: <{element} class=\"{class}\"> is a rectangle the family contour never shaped"
            ));
        }
    }
    Ok(())
}

// A fixture is markup a broken renderer would emit, so the door is tested against the failure itself rather
// than against a sentence describing it. Only the names listed here exist, and an unknown one is refused.
fn surface_fixture(name: &str) -> Result<&'static str, String> {
    match name {
        "" => Ok(""),
        "surface-without-contour" => {
            Ok("  <div class=\"popit-button surface\">fixture</div>\n")
        }
        other => Err(format!("page-fixture-unknown: {other}")),
    }
}

fn render_inner(pins: &serde_json::Value, fixture: &str) -> Result<String, String> {
    let mut out = head(pins);
    let header = pins.get("header").cloned().unwrap_or(serde_json::Value::Null);
    out.push_str("  <header class=\"bar surface\" data-contour=\"card\">\n");
    out.push_str("    <div class=\"mark surface\" data-contour=\"card\" aria-hidden=\"true\"></div>\n");
    out.push_str("    <div class=\"title\">\n");
    out.push_str(&format!("      <h1>{}</h1>\n", esc(&text_of(&header, "title"))));
    out.push_str(&format!(
        "      <p id=\"state\" class=\"state\">{}</p>\n",
        esc(&text_of(&header, "state"))
    ));
    out.push_str("    </div>\n");
    // A header may carry one `action` or an `actions` list. Two buttons are a shape a page needs (a door plus a
    // destructive action), and without the list an author adds the second one to the output by hand.
    let mut header_items: Vec<serde_json::Value> = Vec::new();
    if let Some(items) = header.get("actions").and_then(|v| v.as_array()) {
        header_items.extend(items.iter().cloned());
    }
    if let Some(item) = header.get("action") {
        header_items.push(item.clone());
    }
    for item in &header_items {
        if text_of(item, "kind") == "button" {
            out.push_str(&format!(
                "    <button id=\"{}\" class=\"{}\" data-contour=\"card\" type=\"button\" title=\"{}\">{}</button>\n",
                esc(&text_of(item, "id")),
                esc(&text_of(item, "class")),
                esc(&text_of(item, "title")),
                esc(&text_of(item, "label"))
            ));
        } else {
            out.push_str(&format!("    {}\n", action(item)));
        }
    }
    out.push_str("  </header>\n\n");

    if let Some(blocks) = pins.get("blocks").and_then(|v| v.as_array()) {
        // A chat surface has no prose column: the log, the composer and the footer are siblings of the body.
        // Opening a `main` for them and closing it again would emit an empty wrapper, which is markup the page
        // never needed. The wrapper exists only when there is prose to wrap.
        let special = |item: &serde_json::Value| {
            matches!(text_of(item, "type").as_str(),
                     "chat-log" | "attachment" | "composer" | "footer" | "code-panel")
        };
        let has_prose = blocks.iter().any(|item| !special(item));
        let mut open = false;
        for item in blocks {
            if special(item) {
                if open {
                    out.push_str("  </main>\n");
                    open = false;
                }
                out.push_str(&format!("{}\n", block(item)?));
                continue;
            }
            if !open {
                out.push_str("  <main class=\"steps\">\n");
                open = true;
            }
            out.push_str(&format!("{}\n", block(item)?));
        }
        if open {
            out.push_str("  </main>\n");
        }
        if has_prose {
            out.push('\n');
        }
    }

    for script in pins.get("scripts").and_then(|v| v.as_array()).unwrap_or(&Vec::new()).clone() {
        if script.get("module").and_then(|v| v.as_bool()).unwrap_or(false) {
            out.push_str(&format!(
                "  <script type=\"module\" src=\"./{}\"></script>\n",
                esc(&text_of(&script, "src"))
            ));
        } else {
            out.push_str(&format!(
                "  <script src=\"./{}\"></script>\n",
                esc(&text_of(&script, "src"))
            ));
        }
    }
    out.push_str("</body>\n</html>\n");
    if !fixture.is_empty() {
        let injected = surface_fixture(fixture)?;
        if let Some(at) = out.rfind("</body>") {
            out.insert_str(at, injected);
        }
    }
    contour_contract(&out)?;
    Ok(out)
}

pub fn render(pins: &serde_json::Value) -> Result<String, String> {
    render_inner(pins, "")
}

pub fn render_with(pins: &serde_json::Value, fixture: &str) -> Result<String, String> {
    render_inner(pins, fixture)
}

// Every pinned page this door renders, anywhere in the repo, put through `page --check`: a page that no longer
// matches its pins is `page-not-generated`, and a page whose surfaces the contour never shaped is refused by
// name. One implementation, so the selftest rows and the verify entry point cannot disagree about a page.
pub fn pinned_pages() -> Vec<(bool, String)> {
    let mut found: Vec<std::path::PathBuf> = Vec::new();
    walk_pins(&repo_root(), &mut found);
    found.sort();
    let mut rows: Vec<(bool, String)> = Vec::new();
    for path in found {
        let out = path.with_file_name(
            path.file_name()
                .map(|name| name.to_string_lossy().replace(".pins.json", ".html"))
                .unwrap_or_default(),
        );
        let result = run(
            path.to_string_lossy().as_ref(),
            out.to_string_lossy().as_ref(),
            true,
        );
        let detail = match &result.refusal {
            Some(code) => format!("{code} ({})", out.display()),
            None => format!("{} {} {}", result.state, result.digest, out.display()),
        };
        rows.push((result.held, detail));
    }
    rows
}

fn walk_html(dir: &Path, found: &mut Vec<std::path::PathBuf>) {
    let entries = match fs::read_dir(dir) {
        Ok(entries) => entries,
        Err(_) => return,
    };
    for entry in entries.flatten() {
        let path = entry.path();
        let name = entry.file_name().to_string_lossy().to_string();
        if path.is_dir() {
            if matches!(
                name.as_str(),
                ".git" | "target" | "node_modules" | ".freebuff" | ".cloud-attachments" | ".cargo"
                    | "docs" | "tests" | "runlogs" | "logs"
            ) {
                continue;
            }
            walk_html(&path, found);
        } else if name.ends_with(".html") {
            found.push(path);
        }
    }
}

// A family page is one that links the family control sheet, and every one of those on disk is audited by the
// same contract — whether this door rendered it or another writer did. Vendored pages that never claim the
// control sheet are not family pages and are not counted.
pub fn audit_pages() -> Vec<(bool, String)> {
    let mut found: Vec<std::path::PathBuf> = Vec::new();
    walk_html(&repo_root(), &mut found);
    found.sort();
    let mut rows: Vec<(bool, String)> = Vec::new();
    for path in found {
        let html = match fs::read_to_string(&path) {
            Ok(html) => html,
            Err(_) => continue,
        };
        if !html.contains("controls.css") {
            continue;
        }
        let result = audit(path.to_string_lossy().as_ref());
        let detail = match &result.refusal {
            Some(code) => format!("{code} ({})", path.display()),
            None => format!("{} {} {}", result.state, result.digest, path.display()),
        };
        rows.push((result.held, detail));
    }
    rows
}

fn repo_root() -> std::path::PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .map(Path::to_path_buf)
        .unwrap_or_else(|| Path::new(".").to_path_buf())
}

fn walk_pins(dir: &Path, found: &mut Vec<std::path::PathBuf>) {
    let entries = match fs::read_dir(dir) {
        Ok(entries) => entries,
        Err(_) => return,
    };
    for entry in entries.flatten() {
        let path = entry.path();
        let name = entry.file_name().to_string_lossy().to_string();
        if path.is_dir() {
            if matches!(
                name.as_str(),
                ".git" | "target" | "node_modules" | ".freebuff" | ".cloud-attachments" | ".cargo" | "tests"
            ) {
                continue;
            }
            walk_pins(&path, found);
        } else if name.ends_with(".pins.json") {
            found.push(path);
        }
    }
}

// **The contour admission rule is a kit invariant, not a habit.** These rows are the door's own refusals, the
// renderer path that can produce each one, the ownership check, and every pinned page in the repo. A row that
// goes red means the door would admit a page the family reference forbids, so `selftest` — the kit's own
// verification, the same rows its MCP surface reports — is what stops authoring without the contour.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let page = serde_json::json!({
        "schema": "basement-chat.page/1",
        "title": "selftest",
        "theme": "#0c0e11",
        "styles": ["controls.css", "styles.css"],
        "header": { "title": "selftest", "state": "held" },
        "blocks": [{ "type": "paragraph", "text": "a page that carries the contour" }],
        "scripts": [{ "src": "contour-boot.js", "module": true }]
    });

    // The positive case: a page with the control sheet, the runtime and a contoured surface is admitted.
    match render(&page) {
        Ok(html) => {
            let shaped = html.contains("data-contour=\"card\"") && html.contains("controls.css")
                && html.contains("contour-boot.js");
            rows.push((shaped, "a-page-with-the-contour-is-admitted", format!("{} bytes", html.len())));
        }
        Err(error) => rows.push((false, "a-page-with-the-contour-is-admitted", error)),
    }

    // page-contour-absent: the control sheet is what makes the surfaces contour surfaces.
    let mut bare = page.clone();
    bare["styles"] = serde_json::json!(["styles.css"]);
    match render(&bare) {
        Ok(_) => rows.push((false, "a-page-without-the-control-sheet-is-refused", "admitted".into())),
        Err(error) => rows.push((
            error.starts_with("page-contour-absent"),
            "a-page-without-the-control-sheet-is-refused",
            error,
        )),
    }

    // page-surface-without-contour: the fixture renderer emits exactly the surface a regression would emit.
    match render_with(&page, "surface-without-contour") {
        Ok(_) => rows.push((false, "a-surface-without-the-contour-is-refused", "admitted".into())),
        Err(error) => rows.push((
            error.starts_with("page-surface-without-contour"),
            "a-surface-without-the-contour-is-refused",
            error,
        )),
    }

    match render_with(&page, "not-a-fixture") {
        Ok(_) => rows.push((false, "an-unknown-fixture-is-refused", "admitted".into())),
        Err(error) => rows.push((
            error.starts_with("page-fixture-unknown"),
            "an-unknown-fixture-is-refused",
            error,
        )),
    }

    // page-not-generated: the ownership half of the door, exercised on a file rather than described.
    let scratch = Path::new(env!("CARGO_MANIFEST_DIR")).join("target/selftest");
    let _ = fs::create_dir_all(&scratch);
    let pins_path = scratch.join("tamper.pins.json");
    let out_path = scratch.join("tamper.html");
    // The row must answer the same thing whichever run comes first: a leftover tampered page from a previous
    // run made the first write look refused instead of generated.
    let _ = fs::remove_file(&out_path);
    let written = fs::write(&pins_path, serde_json::to_string(&page).unwrap_or_default()).is_ok();
    let generated = run(pins_path.to_string_lossy().as_ref(), out_path.to_string_lossy().as_ref(), true);
    let mut tampered = false;
    if let Ok(mut html) = fs::read_to_string(&out_path) {
        html.push_str("<!-- hand edit -->\n");
        tampered = fs::write(&out_path, html).is_ok();
    }
    let refused = run(pins_path.to_string_lossy().as_ref(), out_path.to_string_lossy().as_ref(), true);
    let code = refused.refusal.unwrap_or_default();
    rows.push((
        written && generated.held && tampered && code.starts_with("page-not-generated"),
        "a-hand-edited-page-is-refused",
        code,
    ));

    // The landing writer's shape: an inline module that loads the drawing and fills it. It is a page with the
    // contour, so the door admits it; the same page with the fill removed is a page that only looks contoured.
    let inline = "<html><head><link rel=\"stylesheet\" href=\"./controls.css\"></head><body>\
                  <a class=\"popit-button surface\" data-contour=\"card\">x</a>\
                  <script type=\"module\">import { loadContour, fillContours } from './contour.js';\
                  await loadContour('./contour.json'); fillContours(document);</script></body></html>";
    rows.push((
        contour_contract(inline).is_ok(),
        "a-page-with-an-inline-contour-runtime-is-admitted",
        "the landing writer's shape, admitted".to_string(),
    ));
    let dormant = inline.replace("fillContours(document);", "void contour;").replace("fillContours", "");
    let refused_dormant = contour_contract(&dormant).err().unwrap_or_default();
    rows.push((
        refused_dormant.starts_with("page-contour-absent"),
        "a-page-that-imports-the-engine-and-never-fills-is-refused",
        refused_dormant,
    ));

    // audit on a file: the same contract for a page another writer rendered.
    let audited = scratch.join("audited.html");
    let audited_bad = scratch.join("audited-bad.html");
    let _ = fs::write(&audited, inline);
    let _ = fs::write(&audited_bad, "<html><body><div class=\"popit-button surface\">x</div></body></html>");
    let good = audit(audited.to_string_lossy().as_ref());
    let bad = audit(audited_bad.to_string_lossy().as_ref());
    rows.push((
        good.held,
        "an-audited-page-with-the-contour-is-held",
        format!("{} {}", good.state, good.digest),
    ));
    rows.push((
        bad.refusal.as_deref().unwrap_or("").starts_with("page-contour-absent")
            || bad.refusal.as_deref().unwrap_or("").starts_with("page-surface-without-contour"),
        "an-audited-page-without-the-contour-is-refused",
        bad.refusal.unwrap_or_else(|| "held".into()),
    ));

    // Kit-owned negative fixtures: a fixture is refused by the code its own filename names.
    let fixtures = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures");
    let mut fixture_count = 0;
    if let Ok(entries) = fs::read_dir(&fixtures) {
        for entry in entries.flatten() {
            let name = entry.file_name().to_string_lossy().to_string();
            let Some(expected) = name.strip_suffix(".pins.json") else { continue };
            fixture_count += 1;
            let text = fs::read_to_string(entry.path()).unwrap_or_default();
            let pins: serde_json::Value = match serde_json::from_str(&text) {
                Ok(pins) => pins,
                Err(error) => {
                    rows.push((false, "a-fixture-is-refused-by-its-own-name", format!("{name}: not json ({error})")));
                    continue;
                }
            };
            let outcome = render(&pins).err().unwrap_or_else(|| "admitted".into());
            rows.push((
                outcome.starts_with(expected),
                "a-fixture-is-refused-by-its-own-name",
                format!("{name}: {outcome}"),
            ));
        }
    }
    rows.push((
        fixture_count > 0,
        "the-contour-fixtures-exist",
        format!("{fixture_count} fixture(s) under tests/fixtures"),
    ));

    // Every pinned page the door renders, anywhere in this repo: held, or refused by name here.
    let pages = pinned_pages();
    let total = pages.len();
    let refused_pages = pages.iter().filter(|row| !row.0).count();
    for (held, detail) in pages {
        rows.push((held, "a-pinned-page-in-the-repo-holds", detail));
    }
    rows.push((
        refused_pages == 0 && total > 0,
        "every-pinned-page-in-the-repo-holds",
        format!("{total} page(s) through the door, {refused_pages} refused"),
    ));

    // Every family page on disk in this repo, rendered by this door or not.
    let family = audit_pages();
    let family_total = family.len();
    let family_refused = family.iter().filter(|row| !row.0).count();
    for (held, detail) in family {
        rows.push((held, "a-family-page-on-disk-is-audited", detail));
    }
    rows.push((
        family_refused == 0 && family_total > 0,
        "every-family-page-on-disk-holds",
        format!("{family_total} page(s) audited, {family_refused} refused"),
    ));
    rows
}

pub fn run(pins_path: &str, out_path: &str, check: bool) -> PageResult {
    run_with(pins_path, out_path, check, "")
}

// audit applies the same contract to a page another writer already rendered, so the rule covers the family's
// pages and not only the ones this door emits. It writes nothing: it reads the file and answers held or refused.
pub fn audit(html_path: &str) -> PageResult {
    let mut result = PageResult {
        held: false,
        refusal: None,
        path: html_path.to_string(),
        bytes: 0,
        digest: String::new(),
        state: String::new(),
    };
    let html = match fs::read_to_string(html_path) {
        Ok(html) => html,
        Err(error) => {
            result.refusal = Some(format!("page-unreadable: {html_path} ({error})"));
            return result;
        }
    };
    result.bytes = html.len();
    result.digest = format!("blake3:{}", blake3::hash(html.as_bytes()).to_hex());
    match contour_contract(&html) {
        Ok(()) => {
            result.held = true;
            result.state = "page-audited".into();
        }
        Err(error) => result.refusal = Some(error),
    }
    result
}

pub fn run_with(pins_path: &str, out_path: &str, check: bool, fixture: &str) -> PageResult {
    let mut result = PageResult {
        held: false,
        refusal: None,
        path: out_path.to_string(),
        bytes: 0,
        digest: String::new(),
        state: String::new(),
    };
    let pins_text = match fs::read_to_string(pins_path) {
        Ok(text) => text,
        Err(error) => {
            result.refusal = Some(format!("page-pins-unreadable: {pins_path} ({error})"));
            return result;
        }
    };
    let pins: serde_json::Value = match serde_json::from_str(&pins_text) {
        Ok(value) => value,
        Err(error) => {
            result.refusal = Some(format!("page-pins-not-json: {pins_path} ({error})"));
            return result;
        }
    };
    let rendered = match render_inner(&pins, fixture) {
        Ok(text) => text,
        Err(error) => {
            result.refusal = Some(error);
            return result;
        }
    };
    result.bytes = rendered.len();
    result.digest = format!("blake3:{}", blake3::hash(rendered.as_bytes()).to_hex());

    if check {
        match fs::read_to_string(out_path) {
            Ok(existing) if existing == rendered => {
                result.held = true;
                result.state = "page-held".into();
                return result;
            }
            Ok(_) => {
                // The file on disk is not what the pins render: someone authored it by hand. It is not
                // overwritten here, because overwriting is how a hand-written page becomes invisible.
                result.refusal = Some(format!(
                    "page-not-generated: {out_path} is not what {pins_path} renders ({})",
                    result.digest
                ));
                return result;
            }
            Err(_) => {
                if let Err(error) = fs::write(out_path, &rendered) {
                    result.refusal = Some(format!("page-write-failed: {error}"));
                    return result;
                }
                result.held = true;
                result.state = "page-generated-absent".into();
                return result;
            }
        }
    }

    if let Some(parent) = Path::new(out_path).parent() {
        let _ = fs::create_dir_all(parent);
    }
    if let Err(error) = fs::write(out_path, &rendered) {
        result.refusal = Some(format!("page-write-failed: {error}"));
        return result;
    }
    result.held = true;
    result.state = "page-written".into();
    result
}
