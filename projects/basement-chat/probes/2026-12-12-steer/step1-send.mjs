// Step 1: sign in with a bound signing key, send a long first message, and read the control while the turn
// is thinking. The pending key cookie must exist before the form posts, or the account gets no key.
import fs from "node:fs";
const BASE = process.argv[2];
const OUT = process.argv[3];
const PORT = process.argv[4] || "9334";
const FIRST = "Read the file /srv/basement-chat/README.md with read_file. Then list /srv/basement-chat with list_dir. Then write 600 words about what you found.";
fs.mkdirSync(OUT, { recursive: true });
const list = await (await fetch("http://127.0.0.1:" + PORT + "/json/list")).json();
const page = list.find((t) => t.type === "page" && t.url.indexOf(new URL(BASE).host) >= 0) || list.find((t) => t.type === "page");
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const pending = new Map(); const errors = [];
ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { const w = pending.get(m.id); pending.delete(m.id); w(m); return; } if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.text); if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") errors.push(m.params.args.map((a) => a.value || a.description || "").join(" ")); });
function send(method, params) { return new Promise((res, rej) => { const my = ++id; pending.set(my, (m) => m.error ? rej(new Error(m.error.message)) : res(m.result)); ws.send(JSON.stringify({ id: my, method, params: params || {} })); }); }
async function ev(x) { const r = await send("Runtime.evaluate", { expression: x, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails)); return r.result.value; }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function waitFor(x, ms, label) { const s = Date.now(); while (Date.now() - s < ms) { const v = await ev(x); if (v) return v; await sleep(250); } throw new Error("timeout " + label); }
async function shot(n) { const r = await send("Page.captureScreenshot", { format: "png" }); const b = Buffer.from(r.data, "base64"); fs.writeFileSync(OUT + "/" + n + ".png", b); return { file: n + ".png", bytes: b.length }; }
await send("Runtime.enable"); await send("Page.enable");
const shots = [];
await send("Page.navigate", { url: BASE + "/sign-up" });
await waitFor("!!document.getElementById(\"username\")", 25000, "sign-up form");
await sleep(5000);
await ev("(() => { document.getElementById(\"username\").value = \"ala\"; document.getElementById(\"password\").value = \"basement-chat-12\"; document.getElementById(\"confirm\").value = \"basement-chat-12\"; document.getElementById(\"username\").form.requestSubmit(); return true; })()");
await sleep(3000);
if (await ev("location.pathname") !== "/") { await send("Page.navigate", { url: BASE + "/sign-in" }); await waitFor("!!document.getElementById(\"username\")", 25000, "sign-in form"); await sleep(5000); await ev("(() => { document.getElementById(\"username\").value = \"ala\"; document.getElementById(\"password\").value = \"basement-chat-12\"; document.getElementById(\"username\").form.requestSubmit(); return true; })()"); }
await waitFor("location.pathname === \"/\" && document.getElementById(\"state\") && document.getElementById(\"state\").textContent !== \"loading\"", 30000, "signed in");
const me = await ev("fetch(\"/api/me\", { cache: \"no-store\" }).then((r) => r.status)");
shots.push(await shot("00-ready"));
await ev("(() => { const t = document.getElementById(\"text\"); t.value = " + JSON.stringify(FIRST) + "; document.getElementById(\"composer\").requestSubmit(); return true; })()");
const thinking = await waitFor("(() => { const s = document.getElementById(\"send\"); const t = document.getElementById(\"text\"); if (!s || s.textContent !== \"Steer\") return null; return { send_label: s.textContent, send_disabled: s.disabled, input_disabled: t.disabled, busy_line_hidden: document.getElementById(\"busy\").hidden, state_line: document.getElementById(\"state\").textContent }; })()", 45000, "control enabled while thinking");
shots.push(await shot("01-thinking-control-enabled"));
console.log(JSON.stringify({ step: "1", me_status: me, control_while_thinking: thinking, shots, console_errors: errors }, null, 1));
ws.close();
