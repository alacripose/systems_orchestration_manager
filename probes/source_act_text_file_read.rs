/* probe
{
  "name": "source_act_text_file_read",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to read its replacement text from a kept payload when text_file is set?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/source.rs",
    "start_line": 212,
    "end_line": 214,
    "text": "    let content = String::from_utf8(bytes).map_err(|_| Refusal::SourceNotText {\n        path: path.display().to_string(),\n    })?;\n    let replacement_text = if plan.text_file.trim().is_empty() {\n        plan.text.clone()\n    } else {\n        let text_path = resolve_inside(root, &plan.text_file)?;\n        std::fs::read_to_string(&text_path).map_err(|_| Refusal::ActFailed {\n            act: format!(\"read text {}\", text_path.display()),\n        })?\n    };",
    "expect_digest": "blake3:680c50594961f3f01fcf78e4e59041ffab550c68ec238640c9ca7188c473c773",
    "receipt": "projects/cua_clientside_control/reports/source-text-file-read.json"
  }
}
*/
