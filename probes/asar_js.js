// asar_js.js — run one node script against the packaged Desktop app.
// Usage: node asar_js.js <script> [args...]  (ELECTRON_RUN_AS_NODE=1 must be set)
process.env.TOOL_ARGS = JSON.stringify(process.argv.slice(3));
require(process.argv[2]);
