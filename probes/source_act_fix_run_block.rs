/* probe
{
  "name": "source_act_fix_run_block",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to repair the duplicated region-write block in source.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/source.rs",
    "start_line": 224,
    "end_line": 255,
    "text": "    let old_region = region_text(&content, plan.start_line, plan.end_line).ok_or_else(|| {\n        Refusal::SourceRegionInvalid {\n            path: path.display().to_string(),\n            start: plan.start_line,\n            end: plan.end_line,\n            lines: lines_before,\n        }\n    })?;\n    let updated = replace_region(&content, plan.start_line, plan.end_line, &replacement_text)\n        .ok_or_else(|| Refusal::SourceRegionInvalid {\n            path: path.display().to_string(),\n            start: plan.start_line,\n            end: plan.end_line,\n            lines: lines_before,\n        })?;\n    std::fs::write(&path, updated.as_bytes()).map_err(|_| Refusal::ActFailed {\n        act: format!(\"write {}\", path.display()),\n    })?;\n    let readback = std::fs::read(&path).map_err(|_| Refusal::ActFailed {\n        act: format!(\"read back {}\", path.display()),\n    })?;\n    let new_digest = digest(&readback);\n    let expected_digest = digest(updated.as_bytes());\n    if new_digest != expected_digest {\n        return Err(Refusal::SourceDigestMismatch {\n            path: path.display().to_string(),\n            expected: expected_digest,\n            actual: new_digest,\n        });\n    }\n    let replacement_lines = replacement_text.lines().count();",
    "expect_digest": "blake3:0a83dab3fd334dbbf1d60da5011fee779f3626bf8d15615929f1b58a91123421",
    "receipt": "projects/cua_clientside_control/reports/source-fix-run-block.json"
  }
}
*/
