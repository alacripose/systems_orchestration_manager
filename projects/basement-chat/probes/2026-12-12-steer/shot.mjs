// One PNG of the live page, through CDP. argv: PORT OUT_PATH
import fs from "node:fs";
const PORT = process.argv[2] || "9337";
const OUT = process.argv[3];
const list = await (await fetch("http://127.0.0.1:" + PORT + "/json/list")).json();
const page = list.find((t) => t.type === "page" && t.url.indexOf("8448") >= 0);
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let id = 0;
const pending = new Map();
ws.addEventListener("message", (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) {
    pending.get(m.id)(m);
    pending.delete(m.id);
  }
});
const send = (method, params) =>
  new Promise((res, rej) => {
    const my = ++id;
    pending.set(my, (m) => (m.error ? rej(new Error(m.error.message)) : res(m.result)));
    ws.send(JSON.stringify({ id: my, method, params: params || {} }));
  });
await send("Page.enable");
const r = await send("Page.captureScreenshot", { format: "png", fromSurface: false });
const b = Buffer.from(r.data, "base64");
fs.writeFileSync(OUT, b);
console.log(JSON.stringify({ file: OUT, bytes: b.length }));
ws.close();
process.exit(0);
