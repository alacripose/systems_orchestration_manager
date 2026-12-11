/* probe
{
  "name": "source_act_fix_receipt",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to repair the duplicated text_digest and restore the region and line-count fields?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/source.rs",
    "start_line": 260,
    "end_line": 274,
    "text": "    let lines_after = updated.lines().count();\n    let receipt = SourceReceipt {\n        schema: \"popit.cua-source-act/1\",\n        act: ACT,\n        ticket: ticket.to_string(),\n        path: path.display().to_string(),\n        start_line: plan.start_line,\n        end_line: plan.end_line,\n        old_file_digest: old_digest,\n        new_file_digest: new_digest,\n        old_region_digest: digest(old_region.as_bytes()),\n        new_region_digest: digest(new_region.as_bytes()),\n        text_digest: digest(replacement_text.as_bytes()),\n        bytes_written: updated.len(),\n        lines_before,\n        lines_after,\n        elapsed_ms: started.elapsed().as_millis(),\n    };",
    "expect_digest": "blake3:f9863263c5f6ef0211a58580783e019d140ca9f17fa2dfe97e3077bb1dde575d",
    "receipt": "projects/cua_clientside_control/reports/source-fix-receipt.json"
  }
}
*/
