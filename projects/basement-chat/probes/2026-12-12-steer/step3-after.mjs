// Step 3: after the answer lands, read the turn row and the steer row so the frame shows one turn carried it.
import fs from "node:fs";
const BASE = process.argv[2]; const OUT = process.argv[3]; const PORT = process.argv[4] || "9334";
const list = await (await fetch("http://127.0.0.1:" + PORT + "/json/list")).json();
const page = list.find((t) => t.type === "page" && t.url.indexOf(new URL(BASE).host) >= 0);
if (!page) { console.log(JSON.stringify({ step: "3", refused: "no-page" })); process.exit(1); }
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const pending = new Map(); const errors = [];
ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { const w = pending.get(m.id); pending.delete(m.id); w(m); return; } if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.text); });
function send(method, params) { return new Promise((res, rej) => { const my = ++id; pending.set(my, (m) => m.error ? rej(new Error(m.error.message)) : res(m.result)); ws.send(JSON.stringify({ id: my, method, params: params || {} })); }); }
async function ev(x) { const r = await send("Runtime.evaluate", { expression: x, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails)); return r.result.value; }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function waitFor(x, ms, label) { const s = Date.now(); while (Date.now() - s < ms) { const v = await ev(x); if (v) return v; await sleep(500); } throw new Error("timeout " + label); }
async function shot(n) { const r = await send("Page.captureScreenshot", { format: "png" }); const b = Buffer.from(r.data, "base64"); fs.writeFileSync(OUT + "/" + n + ".png", b); return { file: n + ".png", bytes: b.length }; }
await send("Runtime.enable"); await send("Page.enable");
await waitFor("(() => { const s = document.getElementById(\"send\"); return s.textContent === \"Send\" && document.getElementById(\"busy\").hidden; })()", 300000, "turn complete");
const recorded = await ev("(() => { const rows = Array.from(document.querySelectorAll(\"article.msg.system\")); const hit = rows.filter((r) => { const c = r.querySelector(\"span.code\"); return c && c.textContent === \"steer-recorded\"; }); const n = hit[hit.length - 1]; return n ? n.textContent : \"\"; })()");
const turnId = ((recorded || "").match(/t-[0-9a-f]+/) || [])[0] || "";
const turnRow = turnId ? await ev("fetch(\"/api/turn/" + turnId + "\", { cache: \"no-store\" }).then((r) => r.json())") : null;
const steerRows = turnId ? await ev("fetch(\"/api/turn/" + turnId + "/steering?after=0\", { cache: \"no-store\" }).then((r) => r.json())") : null;
const reply = await ev("(() => { const rows = Array.from(document.querySelectorAll(\"article.msg.assistant\")); return rows.length ? rows[rows.length - 1].textContent : \"\"; })()");
const shots = [await shot("05-turn-complete-same-turn")];
console.log(JSON.stringify({ step: "3", steer_line: recorded, turn_id_from_page: turnId, turn_state: turnRow && turnRow.state, turn_reply_head: turnRow && String(turnRow.reply || "").slice(0, 300), steer_rows: steerRows && steerRows.steering, page_reply_head: String(reply).slice(0, 400), page_reply_carries_the_word: String(reply).indexOf("ACKNOWLEDGED") >= 0, shots: shots, console_errors: errors }, null, 1));
ws.close();
