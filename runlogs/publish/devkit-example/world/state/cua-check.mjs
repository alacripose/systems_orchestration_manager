const ws = new WebSocket('ws://127.0.0.1:8787/ws');
const out = [];
let done = false;
let challenge = null;
let draftSeen = false;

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
    } else if (message.refusal === 'permit-nonce-invalid' && challenge) {
      out.push('refused permit-nonce-invalid');
      setTimeout(() => ws.send(JSON.stringify({ type: 'permit', pad: challenge.pad, nonce: challenge.nonce })), 50);
    } else if (message.refusal === 'dom-mutation-not-cua') {
      ws.send(JSON.stringify({ type: 'cua', kind: 'move', x: 560, y: 380 }));
      ws.send(JSON.stringify({ type: 'cua', kind: 'move', x: 560, y: 380 }));
      setTimeout(() => ws.send(JSON.stringify({ type: 'cua', kind: 'key', pad: 'chat', key: 'x' })), 60);
    }
  } else if (message.type === 'permit-required') {
    challenge = message;
    out.push(`permit challenge ${message.pad} ${message.nonce.slice(0, 6)}…`);
    ws.send(JSON.stringify({ type: 'permit', pad: message.pad, nonce: 'wrong-nonce' }));
  } else if (message.type === 'permitted') {
    out.push(`permit ${message.pad}`);
    ws.send(JSON.stringify({ type: 'cua', kind: 'key', pad: 'chat', key: 'x' }));
  } else if (message.type === 'chat-draft') {
    draftSeen = true;
    out.push(`cua draft ${JSON.stringify(message.text)} via ${message.via}`);
    ws.send(JSON.stringify({ type: 'cua', kind: 'move', x: 640, y: 400 }));
  } else if (message.type === 'agent-move') {
    out.push(`cua move ${Math.round(message.x)},${Math.round(message.y)}`);
    if (draftSeen) finish(0);
  }
};

setTimeout(() => finish(1), 6000);
