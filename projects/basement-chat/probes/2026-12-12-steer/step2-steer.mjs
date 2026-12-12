// Step 2: type a steer while the turn is thinking, press Enter, and record the line the page adds. The system
// line carries its code in a span, so the code is matched there and not on the article class.
import fs from "node:fs";
const BASE = process.argv[2]; const OUT = process.argv[3]; const PORT = process.argv[4] || "9334";
const STEER = "STEER-7: stop using tools and answer in one short paragraph that begins with the word ACKNOWLEDGED.";
const list = await (await fetch("http://127.0.0.1:" + PORT + "/json/list")).json();
const page = list.find((t) => t.type === "page" && t.url.indexOf(new URL(BASE).host) >= 0);
if (!page) { console.log(JSON.stringify({ step: "2", refused: "no-page" })); process.exit(1); }
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const pending = new Map(); const errors = [];
ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { const w = pending.get(m.id); pending.delete(m.id); w(m); return; } if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.text); });
function send(method, params) { return new Promise((res, rej) => { const my = ++id; pending.set(my, (m) => m.error ? rej(new Error(m.error.message)) : res(m.result)); ws.send(JSON.stringify({ id: my, method, params: params || {} })); }); }
async function ev(x) { const r = await send("Runtime.evaluate", { expression: x, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails)); return r.result.value; }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function waitFor(x, ms, label) { const s = Date.now(); while (Date.now() - s < ms) { const v = await ev(x); if (v) return v; await sleep(250); } throw new Error("timeout " + label); }
async function shot(n) { const r = await send("Page.captureScreenshot", { format: "png" }); const b = Buffer.from(r.data, "base64"); fs.writeFileSync(OUT + "/" + n + ".png", b); return { file: n + ".png", bytes: b.length }; }
const lineWith = (codes) => "(() => { const rows = Array.from(document.querySelectorAll(\"article.msg.system\")); const hit = rows.filter((r) => { const c = r.querySelector(\"span.code\"); return c && [" + codes + "].indexOf(c.textContent) >= 0; }); const n = hit[hit.length - 1]; return n ? { code: n.querySelector(\"span.code\").textContent, text: n.textContent } : null; })()";
await send("Runtime.enable"); await send("Page.enable");
const before = await ev("(() => { const s = document.getElementById(\"send\"); const t = document.getElementById(\"text\"); return { send_label: s.textContent, send_disabled: s.disabled, input_disabled: t.disabled, busy_line_hidden: document.getElementById(\"busy\").hidden }; })()");
if (before.send_label !== "Steer") { console.log(JSON.stringify({ step: "2", refused: "turn-not-thinking", before: before })); process.exit(2); }
const shots = [];
await ev("(() => { document.getElementById(\"text\").focus(); return true; })()");
await send("Input.insertText", { text: STEER });
const typed = await ev("document.getElementById(\"text\").value");
shots.push(await shot("02-steer-typed"));
await send("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
await send("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13 });
const recorded = await waitFor(lineWith("\"steer-recorded\", \"steer-refused\""), 40000, "steer recorded");
shots.push(await shot("03-steer-recorded"));
const applied = await waitFor(lineWith("\"steer-applied\", \"steer-refused\""), 240000, "steer applied");
shots.push(await shot("04-steer-applied"));
console.log(JSON.stringify({ step: "2", before: before, steer_typed: typed, recorded: recorded, applied: applied, shots: shots, console_errors: errors }, null, 1));
ws.close();
