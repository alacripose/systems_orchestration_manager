// Purpose: post to the page collab route from the signed-in page and quote how the service answers.
// Run: node collab.mjs <devtools-port> <to-name> <text> <out.json>
// sign.js leaves /api/collab unsigned on purpose, so a session key never reaches that route.
import fs from "node:fs";
const [port, to, text, outJson] = process.argv.slice(2);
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
ws.addEventListener("message", (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id && waiting.has(msg.id)) { waiting.get(msg.id)(msg); waiting.delete(msg.id); }
});
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
const send = (method, params = {}) => new Promise((res) => { id += 1; waiting.set(id, res); ws.send(JSON.stringify({ id, method, params })); });
const body = JSON.stringify({ from: "Hollis", to, text, origin: { body: text, controller: "bridge", evidence: "BASEMENT-0008" } });
const answer = await send("Runtime.evaluate", { expression: "(async function(){var r=await fetch(\"/api/collab\",{method:\"POST\",headers:{\"Content-Type\":\"application/json\"},body:" + JSON.stringify(body) + "});return JSON.stringify({status:r.status,text:(await r.text()).slice(0,500)});})()", awaitPromise: true, returnByValue: true });
fs.writeFileSync(outJson, JSON.stringify({ to, text, answered: answer.result.result.value }, null, 2));
ws.close();
