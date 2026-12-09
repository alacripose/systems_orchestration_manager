// Prove the account identity on the live page: header from GET /api/me (signed), account panel, sign-out,
// explicit sign-in as a second account, and a long username at 390 wide.
//
// Usage: node deploy/account-proof.mjs <origin> <first-user> <first-pass> <second-user> <second-pass> <out-dir>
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
const PORT = 9445;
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
  "--window-size=1440,900",
  `${ORIGIN}/sign-up`,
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
  async evaluate(expression) {
    const answer = await this.send("Runtime.evaluate", {
      expression, awaitPromise: true, returnByValue: true,
    });
    if (answer.exceptionDetails) {
      const detail = answer.exceptionDetails.exception;
      throw new Error((detail && (detail.description || detail.value)) || answer.exceptionDetails.text);
    }
    return answer.result.value;
  }
}

await version();
const opened = await (await fetch(
  `http://127.0.0.1:${PORT}/json/new?${encodeURIComponent(`${ORIGIN}/sign-up`)}`, { method: "PUT" },
)).json();
const tab = opened.webSocketDebuggerUrl;
if (!tab) throw new Error(`no-debug-tab: ${JSON.stringify(opened)}`);
const cdp = new Cdp(tab);
await cdp.open();
await cdp.send("Page.enable");
await cdp.send("Runtime.enable");

async function goto(url) {
  const nav = await cdp.send("Page.navigate", { url: `${ORIGIN}${url}` });
  let last = null;
  for (let attempt = 0; attempt < 100; ++attempt) {
    const state = await cdp.evaluate("[location.pathname, document.readyState, document.title]").catch(() => null);
    last = state;
    if (state && state[0] === url.split("?")[0] && state[1] === "complete") return;
    await sleep(150);
  }
  throw new Error(`page-never-ready: ${url} nav=${JSON.stringify(nav)} last=${JSON.stringify(last)}`);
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
  await sleep(400);
  const answer = await cdp.send("Page.captureScreenshot", { format: "png", captureBeyondViewport: false });
  writeFileSync(path.join(OUT, name), Buffer.from(answer.data, "base64"));
}

async function signUp(username, password) {
  await goto("/sign-up");
  // sign.js registers the browser key asynchronously; the form must not post before it does.
  await sleep(1800);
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
  await sleep(1000);
}

async function signIn(username, password) {
  await goto("/sign-in");
  await sleep(1800);
  await cdp.evaluate(`(() => {
    const set = (name, value) => {
      const field = document.querySelector('[name="' + name + '"]');
      field.value = value;
      field.dispatchEvent(new Event('input', { bubbles: true }));
    };
    set('username', ${JSON.stringify(username)});
    set('password', ${JSON.stringify(password)});
    document.querySelector('form.auth-form').requestSubmit();
    return true;
  })()`);
  await waitFor(
    `location.pathname === '/' && document.querySelector('#who') && !document.querySelector('#who').hidden`,
    `signed-in:${username}`,
  );
  await sleep(1000);
}

async function signOut() {
  await cdp.evaluate("document.querySelector('#signout').click(); true");
  await waitFor("location.pathname === '/sign-in'", "signed-out");
}

async function panel() {
  await cdp.evaluate("document.querySelector('#account').click(); true");
  const text = await waitFor(`(() => {
    const rows = [...document.querySelectorAll('.msg.system')];
    const last = rows[rows.length - 1];
    return last && last.textContent.includes('Signed in as') ? last.textContent : '';
  })()`, "account-panel");
  return text;
}

// Scroll after the 390 layout is set, so the reflowed panel body lands in frame above the composer.
async function scrollPanel() {
  const where = await cdp.evaluate(`(() => {
    const rows = [...document.querySelectorAll('.msg.system')];
    const last = rows[rows.length - 1];
    last.scrollIntoView({ block: 'center' });
    const composer = document.querySelector('#composer') || document.querySelector('form');
    const height = composer ? composer.getBoundingClientRect().height : 0;
    window.scrollBy(0, -Math.round(height / 2));
    return { top: Math.round(last.getBoundingClientRect().top), composer: Math.round(height) };
  })()`);
  await sleep(400);
  return where;
}

async function signedOutShot(name, width, height) {
  await shot(name, width, height);
  const who = await cdp.evaluate("document.querySelector('#who') ? document.querySelector('#who').textContent : 'no header'");
  const where = await cdp.evaluate("location.pathname");
  return { name, width, path: where, header: who };
}

async function record(label, width, height) {
  const who = await cdp.evaluate("document.querySelector('#who').textContent");
  const machine = await cdp.evaluate("document.querySelector('#origin').textContent");
  const machineTitle = await cdp.evaluate("document.querySelector('#origin').title");
  const body = await cdp.evaluate("fetch('/api/me', { cache: 'no-store' }).then(r => r.text())");
  await shot(`${label}-${width}.png`, width, height);
  return { label, width, header: who, machine, machineTitle, me: body };
}

const rows = [];
await signUp(FIRST_USER, FIRST_PASS);
rows.push(await record("first-390", 390, 844));
rows.push(await record("first-desktop", 1440, 900));

await signOut();
const signedOut390 = await signedOutShot("signed-out-390.png", 390, 844);
const signedOutDesktop = await signedOutShot("signed-out-desktop.png", 1440, 900);
const afterSignout = {
  path: await cdp.evaluate("location.pathname"),
  header: await cdp.evaluate("document.querySelector('#who') ? document.querySelector('#who').textContent : 'no header'"),
  captures: [signedOut390, signedOutDesktop],
};

// Create the second account, sign out, and sign it in through /sign-in. That is the explicit sign-in path.
await signUp(SECOND_USER, SECOND_PASS);
await signOut();
await signIn(SECOND_USER, SECOND_PASS);
rows.push(await record("second-390", 390, 844));
rows.push(await record("second-desktop", 1440, 900));
const panelText = await panel();
await shot("second-panel-390.png", 390, 844);
const panelScroll = await scrollPanel();
await shot("second-panel-390.png", 390, 844);
await shot("second-panel-desktop.png", 1440, 900);

const evidence = {
  rows, afterSignout, panel: panelText, panelScroll,
  panelCapture: "second-panel-390.png",
  panelCaptureDesktop: "second-panel-desktop.png",
};
writeFileSync(path.join(OUT, "evidence.json"), JSON.stringify(evidence, null, 2));
console.log(JSON.stringify(evidence, null, 2));
chrome.kill();
process.exit(0);
