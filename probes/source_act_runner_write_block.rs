//! Source act: teach the runner a `write` declaration, so a new file can be created through the door.
//!
//! The write act has existed since the runner was written; only the probe declaration was missing. A new file has
//! no prior digest, so the source act's guard cannot apply to its first creation. The write act returns the digest
//! of what it wrote, and every later change to that file goes through the source act.
/* probe
{
  "name": "source_act_runner_write_block",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to add the write-probe block to runner.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/runner.rs",
    "start_line": 336,
    "end_line": 336,
    "text": "    if let Some(write) = value.get(\"write\") {\n        let path = write[\"path\"].as_str().ok_or_else(|| Refusal::ActFailed {\n            act: format!(\"probe {name}: write has no path\"),\n        })?;\n        let body = if let Some(file) = write[\"body_file\"].as_str() {\n            let body_path = root.join(file);\n            std::fs::read_to_string(&body_path).map_err(|_| Refusal::ActFailed {\n                act: format!(\"probe {name}: body_file {} is unreadable\", body_path.display()),\n            })?\n        } else {\n            write[\"body\"].as_str().unwrap_or(\"\").to_string()\n        };\n        return Ok(Probe { name: name.to_string(), ticket, acts: vec![Act::Write { path: PathBuf::from(path), body }] });\n    }\n    if value.get(\"source\").is_some() {",
    "expect_digest": "blake3:473ed11f0f123a1de0bd63afcc718eeb0117af358ecd4571dd15e2c0621a73c1",
    "receipt": "projects/cua_clientside_control/reports/source-runner-write-block.json"
  }
}
*/
