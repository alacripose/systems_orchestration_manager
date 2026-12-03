const ws = new WebSocket('ws://127.0.0.1:8787/ws');
const out = [];
let done = false;

const finish = (code) => {
  if (done) return;
  done = true;
  console.log(out.join('\n'));
  try { ws.close(); } catch {}
  process.exit(code);
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  if (message.type === 'welcome') {
    ws.send(JSON.stringify({ type: 'hello' }));
  } else if (message.type === 'you') {
    out.push(`seat ${message.agent.id} role ${message.agent.role} name ${message.agent.name}`);
    ws.send(JSON.stringify({ type: 'move', x: 10, y: 10 }));
  } else if (message.type === 'refused') {
    out.push(`refused ${message.refusal}`);
    if (message.refusal === 'body-control-not-cua') {
      ws.send(JSON.stringify({ type: 'pad', pad: 'note', value: 'direct write' }));
    } else if (message.refusal === 'dom-mutation-not-cua') {
      ws.send(JSON.stringify({ type: 'cua', kind: 'key', pad: 'chat', key: 'x' }));
    }
  } else if (message.type === 'chat-draft') {
    out.push(`cua draft ${JSON.stringify(message.text)} via ${message.via}`);
    ws.send(JSON.stringify({ type: 'cua', kind: 'move', x: 640, y: 400 }));
  } else if (message.type === 'agent-move') {
    out.push(`cua move ${Math.round(message.x)},${Math.round(message.y)}`);
    finish(0);
  }
};

setTimeout(() => finish(1), 5000);
