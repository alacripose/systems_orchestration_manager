`prose_check.py` checks staged paths against the pinned family gate.
`prose_draft.py` runs the pinned family prose writer and gate on a short draft (`--copy` for UI copy).

Skydive from a project root, or pass --project <dir>; the tool uses that root for logs/stream:
node F:/Documents/systems_orchestration_manager/tools/skydive/client.mjs --project <dir> call cursor_start '{"agent":"Lark"}'
node F:/Documents/systems_orchestration_manager/tools/skydive/turn_publish.mjs --project <dir> --agent Lark
node F:/Documents/systems_orchestration_manager/tools/skydive/client.mjs --project <dir> call surface_stop '{"agent":"Lark"}'
