// Look at the open page without touching it: what the state line says, whether the busy line shows, and the
// last rows in the log. Used while a probe run is in flight, from a second devtools connection.
import fs from 'node:fs';

const out = process.argv[2] || '/tmp/page-look.json';
const list = await (await fetch('http://127.0.0.1:9222/json/list')).json();
const page = list.find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((resolve) => ws.addEventListener('open', resolve));
let id = 0;
const pending = new Map();
ws.addEventListener('message', (event) => {
  const message = JSON.parse(event.data);
  const wait = message.id && pending.get(message.id);
  if (!wait) return;
  pending.delete(message.id);
  wait(message);
});
function send(method, params) {
  return new Promise((resolve, reject) => {
    const myId = ++id;
    pending.set(myId, (m) => (m.error ? reject(new Error(m.error.message)) : resolve(m.result)));
    ws.send(JSON.stringify({ id: myId, method, params: params || {} }));
  });
}
const expression = `(() => {
  const rows = Array.from(document.querySelectorAll('article.msg'));
  const assistants = rows.filter((n) => n.classList.contains('assistant'));
  return {
    url: location.href,
    state: (document.getElementById('state') || {}).textContent,
    busyHidden: (document.getElementById('busy') || {}).hidden,
    input: (document.getElementById('text') || {}).value,
    rows: rows.length,
    assistants: assistants.length,
    last: assistants.length ? assistants[assistants.length - 1].textContent.slice(0, 300) : '',
    tail: rows.slice(-4).map((n) => n.className + ' :: ' + n.textContent.slice(0, 120))
  };
})()`;
const result = await send('Runtime.evaluate', { expression, returnByValue: true });
fs.writeFileSync(out, JSON.stringify(result.result.value, null, 1));
console.log(JSON.stringify(result.result.value).slice(0, 900));
ws.close();
