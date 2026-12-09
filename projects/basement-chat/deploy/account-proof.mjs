// Sign two different accounts in on one browser profile and record what the header and GET /api/me say.
//
// Usage: node deploy/account-proof.mjs <origin> <first-user> <first-pass> <second-user> <second-pass> <out-dir>
//
// The page's own sign.js registers the browser key on sign-up; /api/me is a signed request. Nothing here
// reads an OS user or a host name. Chromium is driven over CDP with Node's built-in WebSocket.
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const [ORIGIN, FIRST_USER, FIRST_PASS, SECOND_USER, SECOND_PASS, OUT] = process.argv.slice(2);
if (!OUT) {
  console.error("usage: account-proof.mjs <origin> <first-user> <first-pass> <second-user> <second-pass> <out-dir>");
  process.exit(2);
}
mkdirSync(OUT, { recursive: true });
const PORT = 9444;
const HOST = process.env.LOCALAPPDATA
  ? path.join(process.env.LOCALAPPDATA, "ms-playwright", "chromium-1243", "chrome-win64", "chrome.exe")
  : "chrome";
const here = path.dirname(fileURLToPath(import.meta.url));
const PROFILE = path.join(here, "..", "runlogs", "browser-profile-accounts");
mkdirSync(PROFILE, { recursive: true });

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

const chrome = spawn(HOST, [
  "--headless=new",
  `--remote-debugging-port=${PORT}`,
  "--ignore-certificate-errors",
  `--user-data-dir=${PROFILE}`,
  "--no-first-run",
  "--no-default-browser-check",
  "--disable-gpu",
  "--window-size=1440,999",
  "about:blank",
], { stdio: "ignore" });

async function version() {
  for (let attempt = 0; attempt < 60; ++attempt) {
    try {
      const response = await fetch(`http://127.0.0.1:${PORT}/json/version`);
      if (response.ok) return await response.json();
    } catch {}
    await sleep(250);
  }
  throw new Error("chrome-never-answered-on-cdp");
}

class Cdp {
  constructor(url) {
    this.socket = new WebSocket(url);
    this.id = 0;
    this.pending = new Map();
    this.handlers = new Map();
    this.socket.addEventListener("message", (event) => {
      const message = JSON.parse(event.data);
      if (message.id !== undefined) {
        const entry = this.pending.get(message.id);
        if (!entry) return;
        this.pending.delete(message.id);
        if (message.error) entry.reject(new Error(JSON.stringify(message.error)));
        else entry.resolve(message.result);
        return;
      }
      for (const handler of this.handlers.get(message.method) || []) handler(message.params);
    });
  }
  open() {
    return new Promise((resolve, reject) => {
      this.socket.addEventListener("open", resolve, { once: true });
      this.socket.addEventListener("error", reject, { once: true });
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.socket.send(JSON.stringify({ id, method, params }));
      setTimeout(() => {
        if (this.pending.has(id)) {
          this.pending.delete(id);
          reject(new Error(`cdp-timeout: ${method}`));
        }
      }, 45000);
    });
  }
  on(method, handler) {
    if (!this.handlers.has(method)) this.handlers.set(method, []);
    this.handlers.get(method).push(handler);
  }
  async evaluate(expression) {
    const answer = await this.send("Runtime.evaluate", {
      expression,
      awaitPromise: true,
      returnByValue: true,
    });
    if (answer.exceptionDetails) {
      const detail = answer.exceptionDetails.exception;
      throw new Error((detail && (detail.description || detail.value)) || answer.exceptionDetails.text);
    }
    return answer.result.value;
  }
}

const info = await version();
const tab = info.webSocketDebuggerUrl
  ? (await (await fetch(`http://127.0.0.1:${PORT}/json/new?about:blank`, { method: "PUT" })).json()).webSocketDebuggerUrl
  : null;
if (!tab) throw new Error("no-debug-tab");
const cdp = new Cdp(tab);
await cdp.open();
await cdp.send("Page.enable");
await cdp.send("Runtime.enable");
await cdp.send("Network.enable");
await cdp.send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });

async function goto(url) {
  await cdp.send("Page.navigate", { url: `${ORIGIN}${url}` });
  for (let attempt = 0; attempt < 80; ++attempt) {
    const ready = await cdp.evaluate("document.readyState").catch(() => "loading");
    if (ready === "complete") return;
    await sleep(150);
  }
  throw new Error(`page-never-ready: ${url}`);
}

async function waitFor(expression, label) {
  for (let attempt = 0; attempt < 120; ++attempt) {
    const value = await cdp.evaluate(expression).catch(() => null);
    if (value) return value;
    await sleep(200);
  }
  throw new Error(`wait-timeout: ${label}`);
}

async function shot(name, width, height) {
  await cdp.send("Emulation.setDeviceMetricsOverride", {
    width, height, deviceScaleFactor: width < 500 ? 2 : 1, mobile: width < 500,
  });
  await sleep(450);
  const answer = await cdp.send("Page.captureScreenshot", { format: "png", captureBeyondViewport: false });
  writeFileSync(path.join(OUT, name), Buffer.from(answer.data, "base64"));
}

async function signUp(username, password) {
  await goto("/sign-up");
  await cdp.evaluate(`(() => {
    const set = (name, value) => {
      const field = document.querySelector('[name="' + name + '"]');
      field.value = value;
      field.dispatchEvent(new Event('input', { bubbles: true }));
    };
    set('username', ${JSON.stringify(username)});
    set('password', ${JSON.stringify(password)});
    set('confirm', ${JSON.stringify(password)});
    document.querySelector('form.auth-form').requestSubmit();
    return true;
  })()`);
  await waitFor(
    `location.pathname === '/' && document.querySelector('#who') && !document.querySelector('#who').hidden`,
    `header-account:${username}`,
  );
  await sleep(1200);
}

async function record(label, width, height) {
  const who = await cdp.evaluate("document.querySelector('#who').textContent");
  const machine = await cdp.evaluate("document.querySelector('#origin').textContent");
  const body = await cdp.evaluate("fetch('/api/me', { cache: 'no-store' }).then(r => r.text())");
  await shot(`${label}-${width}.png`, width, height);
  return { label, width, header: who, machine, me: body };
}

const rows = [];
await signUp(FIRST_USER, FIRST_PASS);
rows.push(await record("first-390", 390, 844));
rows.push(await record("first-desktop", 1440, 900));

await cdp.evaluate("document.querySelector('#signout').click(); true");
await waitFor("location.pathname === '/sign-in'", "signed-out");
const afterSignout = {
  header: await cdp.evaluate("document.querySelector('#who') ? document.querySelector('#who').textContent : 'no header'"),
  path: await cdp.evaluate("location.pathname"),
};

await signUp(SECOND_USER, SECOND_PASS);
rows.push(await record("second-390", 390, 844));
rows.push(await record("second-desktop", 1440, 900));

writeFileSync(path.join(OUT, "evidence.json"), JSON.stringify({ rows, afterSignout }, null, 2));
console.log(JSON.stringify({ rows, afterSignout }, null, 2));
chrome.kill();
process.exit(0);
