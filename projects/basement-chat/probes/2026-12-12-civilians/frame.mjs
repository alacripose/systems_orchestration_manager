// Purpose: take one headless frame of a page and its console errors, so a run leaves a picture and not a claim.
// Run: node frame.mjs <devtools-port> <url> <out.png> <out.json> [public-key-pin]
// The browser must already listen on the DevTools port. No window opens. No real pointer moves.
import fs from "node:fs";
const [port, url, outPng, outJson] = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function page() {
  for (let i = 0; i < 80; i += 1) {
    try {
      const list = await (await fetch("http://127.0.0.1:" + port + "/json/list")).json();
      const found = list.find((t) => t.type === "page");
      if (found) return found;
    } catch (_) {}
    await sleep(250);
  }
  throw new Error("no-page");
}
const target = await page();
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const waiting = new Map();
const events = [];
ws.addEventListener("message", (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id && waiting.has(msg.id)) { waiting.get(msg.id)(msg); waiting.delete(msg.id); }
  else if (msg.method) events.push(msg);
});
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
const send = (method, params = {}) => new Promise((res) => { id += 1; waiting.set(id, res); ws.send(JSON.stringify({ id, method, params })); });
await send("Page.enable");
await send("Runtime.enable");
await send("Log.enable");
await send("Page.navigate", { url });
await sleep(6000);
const shot = await send("Page.captureScreenshot", { format: "png" });
if (shot.result && shot.result.data) fs.writeFileSync(outPng, Buffer.from(shot.result.data, "base64"));
const title = await send("Runtime.evaluate", { expression: "document.title", returnByValue: true });
const bad = events.filter((e) => e.method === "Runtime.exceptionThrown" || e.method === "Log.entryAdded").map((e) => e.params);
fs.writeFileSync(outJson, JSON.stringify({ url, title: title.result.result.value, errors: bad }, null, 2));
ws.close();
