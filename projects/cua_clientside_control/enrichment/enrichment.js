(function () {
  'use strict';
  var out = document.getElementById('out');
  function agent() { return document.getElementById('agent').value.trim(); }
  function show(value) { out.textContent = typeof value === 'string' ? value : JSON.stringify(value, null, 2); }
  async function call(path, body) {
    try {
      var init = body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {};
      var response = await fetch(path, init);
      var text = await response.text();
      try { show({ status: response.status, body: JSON.parse(text) }); }
      catch (e) { show({ status: response.status, body: text }); }
      if (response.ok) await load();
    } catch (error) { show(String(error)); }
  }
  async function load() {
    if (!agent()) { show('Name the civilian first.'); return; }
    try {
      var response = await fetch('/api/enrichment?agent=' + encodeURIComponent(agent()));
      var text = await response.text();
      try { show({ status: response.status, body: JSON.parse(text) }); }
      catch (e) { show({ status: response.status, body: text }); }
    } catch (error) { show(String(error)); }
  }
  document.getElementById('load').onclick = load;
  document.getElementById('journal').onclick = function () {
    call('/api/enrichment/journal', { agent: agent(), text: document.getElementById('note').value });
  };
  document.getElementById('digest').onclick = function () {
    call('/api/enrichment/digest', { agent: agent() });
  };
  document.getElementById('buy').onclick = function () {
    call('/api/enrichment/plants', { agent: agent(), action: 'buy' });
  };
  Array.prototype.forEach.call(document.querySelectorAll('.plant-act'), function (button) {
    button.onclick = function () {
      call('/api/enrichment/plants', { agent: agent(), action: button.getAttribute('data-action') });
    };
  });
  document.getElementById('shared').onclick = function () {
    var body = {
      agent: agent(),
      kind: document.getElementById('kind').value,
      action: document.getElementById('action').value,
      play_id: Number(document.getElementById('play_id').value || 0),
      text: document.getElementById('shared-text').value
    };
    if (body.kind === 'relay') body.action = 'post';
    call('/api/enrichment/shared', body);
  };
  load();
})();
