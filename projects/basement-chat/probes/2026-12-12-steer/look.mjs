// Look at the chat page without touching it, and print the visible text tail.
const PORT = process.argv[3] || "9334";
const list = await (await fetch("http://127.0.0.1:" + PORT + "/json/list")).json();
const page = list.find((t) => t.type === "page" && t.url.indexOf(new URL(process.argv[2]).host) >= 0);
if (!page) { console.log(JSON.stringify({ held: false, refusal: "no-page" })); process.exit(1); }
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const pending = new Map();
ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { const w = pending.get(m.id); pending.delete(m.id); w(m); } });
function send(method, params) { return new Promise((res) => { const my = ++id; pending.set(my, (m) => res(m)); ws.send(JSON.stringify({ id: my, method, params: params || {} })); }); }
const r = await send("Runtime.evaluate", { returnByValue: true, expression: "document.body.innerText.slice(-1800)" });
console.log(JSON.stringify(r).slice(0, 1200));
ws.close();
