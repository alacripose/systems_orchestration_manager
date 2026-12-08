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
                "  </form>"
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
fn contour_contract(html: &str) -> Result<(), String> {
    if !html.contains("controls.css") {
        return Err("page-contour-absent: the page does not link the family control sheet".into());
    }
    if !html.contains("contour-boot.js") {
        return Err("page-contour-absent: the page does not load the contour runtime".into());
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

pub fn render(pins: &serde_json::Value) -> Result<String, String> {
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
    if let Some(item) = header.get("action") {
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
            matches!(text_of(item, "type").as_str(), "chat-log" | "attachment" | "composer" | "footer")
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
    contour_contract(&out)?;
    Ok(out)
}

pub fn run(pins_path: &str, out_path: &str, check: bool) -> PageResult {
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
    let rendered = match render(&pins) {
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
