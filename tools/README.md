`prose_check.py` checks staged paths against the pinned family gate.
`prose_draft.py` runs the pinned family prose writer and gate on a short draft (`--copy` for UI copy).

Skydive from any project root; the office tool uses that root for logs/stream:
node F:/Documents/systems_orchestration_manager/tools/skydive/client.mjs call cursor_start '{"agent":"Lark"}'
node F:/Documents/systems_orchestration_manager/tools/skydive/turn_publish.mjs --agent Lark
node F:/Documents/systems_orchestration_manager/tools/skydive/client.mjs call surface_stop '{"agent":"Lark"}'
