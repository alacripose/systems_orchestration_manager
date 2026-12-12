// Purpose: make the account in the page itself, so sign.js registers the Ed25519 key before any submit.
// Run: node signup.mjs <devtools-port> <base-url> <out.json> <out.png>
// The page must answer /sign-up. No window opens. No real pointer moves.
import fs from "node:fs";
const [port, base, outJson, outPng] = process.argv.slice(2);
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
const evaluate = async (expression, awaitPromise = false) => {
  const r = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise });
  return r.result && r.result.result ? r.result.result.value : null;
};
await send("Page.enable");
await send("Runtime.enable");
await send("Network.enable");
await send("Page.navigate", { url: base + "/sign-up" });
await sleep(5000);
const before = await evaluate("JSON.stringify({title: document.title, key: localStorage.getItem(\"basement.signing.pkcs8\") ? \"present\" : \"absent\"})");
const filled = await evaluate("(function(){function set(el,v){var s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,\"value\").set;s.call(el,v);el.dispatchEvent(new Event(\"input\",{bubbles:true}));}set(document.getElementById(\"username\"),\"Hollis\");set(document.getElementById(\"password\"),\"hollis-civilian-2026\");set(document.getElementById(\"confirm\"),\"hollis-civilian-2026\");document.querySelector(\"form[action=\\\"/sign-up\\\"] button[type=submit]\").click();return \"pressed\";})()");
await sleep(7000);
const after = await evaluate("(async function(){var out={href:location.href,title:document.title};try{var me=await fetch(\"/api/me\");out.me_status=me.status;out.me=await me.text();}catch(e){out.me_error=String(e);}return JSON.stringify(out);})()", true);
const cookies = await send("Network.getAllCookies");
const shot = await send("Page.captureScreenshot", { format: "png" });
if (shot.result && shot.result.data) fs.writeFileSync(outPng, Buffer.from(shot.result.data, "base64"));
fs.writeFileSync(outJson, JSON.stringify({ before, filled, after, cookies: ((cookies.result || {}).cookies || []).filter((c) => c.domain === "127.0.0.1") }, null, 2));
ws.close();
