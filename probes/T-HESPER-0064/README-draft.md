# kiroku wiring backup and turn-off steps

This folder keeps the pre-wiring backup `mcp_config.pre` and this README.

The kept backup `mcp_config.pre` is **0 bytes**. Its digest is `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`, and its sha256 is `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. An empty file is the exact original state of `C:/Users/ala/.gemini/config/mcp_config.json` before the kiroku entry was added, so it is a valid restore target for that state, but it is not a backup of the current wired 378-byte settings file. Do not treat this empty file as a copy of the wired settings.

The switch is on when `mcpServers.kiroku` is present in `C:/Users/ala/.gemini/config/mcp_config.json`, and off when it is absent. Antigravity App, IDE and CLI share that one file, and each reads it at start, so restart the apps after editing.

## Exact turn-off steps, one line each

1. Close every running Antigravity App, IDE and CLI session before editing.
2. Keep a byte copy of the current `C:/Users/ala/.gemini/config/mcp_config.json` in a safe place.
3. Replace `C:/Users/ala/.gemini/config/mcp_config.json` with this kept 0-byte `mcp_config.pre` to restore the empty original state, or edit the JSON to remove only `mcpServers.kiroku` and keep every other key.
4. Read the file back and confirm bytes 0 and digest `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` if you used the kept backup.
5. Stop any kiroku daemon running for `data-live` by writing an empty `.daemon.stop` file in `F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-live/`; if you edited the JSON instead, also confirm `mcpServers.kiroku` is absent and no other server entry was dropped.
6. Restart Antigravity App, IDE and CLI so all three read the absent key.

## Current wired state

The current wired live settings file is 378 bytes with digest `blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29`. The kiroku entry runs the installed binary `F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe` (version 1.4.12, 18,515,968 bytes) with args `["mcp"]` and env `KIROKU_DATA_DIR`, `KIROKU_AGENT_ID`, `KIROKU_BRIEF_BUDGET`. A running Antigravity session must be restarted before it loads a changed file. No Antigravity session has been started against this wiring, so host load is still unproven.
