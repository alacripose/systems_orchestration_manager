//! Family mail pager page served over family TLS by the provider.
pub const HTML: &str = r#"<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Family Mail</title>
<style>
body{margin:0;background:#101418;color:#e8edf2;font:15px/1.45 system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:18px}
h1{font-size:22px;margin:0 0 4px} .sub{color:#8fa3b5;font-size:13px;margin-bottom:14px}
section{background:#18212a;border:1px solid #2b3a47;border-radius:10px;padding:12px;margin:10px 0}
label{display:block;font-size:12px;color:#9fb3c5;margin:8px 0 2px}
input,select,textarea,button{font:inherit;border-radius:6px;border:1px solid #35495b;background:#0e151b;color:#e8edf2;padding:7px}
input,select,textarea{width:100%;box-sizing:border-box} textarea{min-height:70px}
button{background:#245a7a;border-color:#3a789c;cursor:pointer;margin-top:8px}
button.alt{background:#2d3a45;border-color:#44586a}
.row{display:flex;gap:8px;flex-wrap:wrap}.row>*{flex:1;min-width:140px}
.msg{border-top:1px solid #2b3a47;padding:8px 0;font-size:14px}
.msg:first-child{border-top:0} .digest{font-family:ui-monospace,monospace;font-size:11px;color:#86c5e8;word-break:break-all}
.notice{color:#ffd479;font-weight:600} pre{white-space:pre-wrap;background:#0d1318;padding:9px;border-radius:6px}
</style></head><body><main>
<h1>Family Mail</h1><div class="sub">Internal civilian mail on family TLS, family certs, Ed25519 signed envelopes and BLAKE3 digests. No third-party provider.</div>
<section><div class="row"><div><label>Civilian mailbox</label><select id="member"></select></div><div><label>Status</label><div id="status" style="padding-top:7px;color:#9fb3c5">loading…</div></div></div>
<button onclick="refresh()">Check mail</button> <button class="alt" onclick="loadAddresses()">Reload mailboxes</button></section>
<section><h3 style="margin:0 0 4px;font-size:16px">Arrival notices</h3><div id="notices"></div></section>
<section><h3 style="margin:0 0 4px;font-size:16px">Inbox</h3><div id="inbox"></div></section>
<section><h3 style="margin:0 0 4px;font-size:16px">Read mail</h3><div id="reading" class="sub">Pick a message above.</div></section>
<section><h3 style="margin:0 0 4px;font-size:16px">Send mail</h3>
<label>From</label><select id="from"></select>
<label>To</label><select id="to"></select>
<label>Subject</label><input id="subject" value="Hello from family mail">
<label>Body</label><textarea id="body">A real internal message over signed family mail.</textarea>
<button onclick="sendMail()">Send signed mail</button></section>
</main><script>
let members=[];
function esc(v){return String(v==null?"":v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function api(path,body){const r=await fetch(path,body?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}:{});const j=await r.json();if(!j.held)throw new Error(j.refusal||"route-refused");return j;}
function fill(sel,items){const el=document.getElementById(sel);el.innerHTML=items.map(m=>`<option value="${esc(m.key)}">${esc(m.name)} &lt;${esc(m.address)}&gt;</option>`).join("");}
async function loadAddresses(){const j=await api("/api/family-mail/addresses");members=j.addresses;const opts=members.map(m=>({key:m.key,name:m.name,address:m.address}));fill("member",opts);fill("from",opts);fill("to",opts.slice().reverse());document.getElementById("to").value=(opts.find(m=>m.key!=="mira")||opts[0]||{}).key||"";document.getElementById("status").textContent=members.length+" mailboxes registered";await refresh();}
function current(){return document.getElementById("member").value;}
async function refresh(){try{const m=current();const n=await api("/api/family-mail/notices",{member:m});const l=await api("/api/family-mail/list",{member:m});
document.getElementById("notices").innerHTML=n.count?n.notices.map(x=>`<div class="msg"><span class="notice">New mail from ${esc(x.from)}</span>: ${esc(x.subject)} <span class="digest">${esc(x.message_digest)}</span></div>`).join(""):'<span class="sub">No unread mail.</span>';
document.getElementById("inbox").innerHTML=l.count?l.messages.map(x=>`<div class="msg"><b>${esc(x.subject)}</b> from ${esc(x.from)} · ${esc(x.sent_at)} ${x.read?"· read":"· <span class=\\"notice\\">unread</span>"}<br><span class="digest">${esc(x.message_digest)}</span><br><button class="alt" onclick="readMail('${esc(x.id)}')">Read</button></div>`).join(""):'<span class="sub">Empty inbox.</span>';
}catch(e){document.getElementById("notices").textContent="refused: "+e.message;}}
async function readMail(id){try{const j=await api("/api/family-mail/read",{member:current(),id});const m=j.mail;document.getElementById("reading").innerHTML=`<b>${esc(m.subject)}</b><br>from ${esc(m.from)} to ${esc(m.to)} at ${esc(m.sent_at)}<pre>${esc(m.body)}</pre><span class="digest">message digest: ${esc(m.message_digest)}<br>envelope: ${esc(JSON.stringify(m.envelope.signers))}</span><br><span class="notice">${esc(j.verification.verification)}</span>`;await refresh();}catch(e){document.getElementById("reading").textContent="refused: "+e.message;}}
async function sendMail(){try{const j=await api("/api/family-mail/send",{from:document.getElementById("from").value,to:document.getElementById("to").value,subject:document.getElementById("subject").value,body:document.getElementById("body").value});document.getElementById("status").textContent="Sent "+j.message_digest;document.getElementById("member").value=j.to_mailbox.key;await refresh();}catch(e){document.getElementById("status").textContent="refused: "+e.message;}}
loadAddresses();
</script></body></html>"#;
