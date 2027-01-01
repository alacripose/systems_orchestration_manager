import fs from 'node:fs';
const p = 'lives/buffy/tree/route/buffy-inbox/door-route-2026-12-31.md';
const note = [
  '',
  '## Box off LAN on 2027-01-01; ask and runbook to Marlowe and Oriel; runner covers chat-app-down — 2027-01-01T00:20Z',
  '',
  '- Measured from the tower at 00:16Z: `ping -n 3 192.168.0.15` -> timeout and `Reply from 192.168.0.2: Destination host unreachable`; `arp -a` -> no entry for 192.168.0.15; TCP connect to 22 and 8443 on all of 192.168.0.1 to .254 -> none open; router 192.168.0.1 answers ping (1 ms) but its web page gives code 000 after 5 s. So the box is off the LAN and is not at another address on this subnet.',
  '- Door route moved: `route/state/current.json` = `https://scuba-dennis-districts-conclude.trycloudflare.com` (updated 00:19:03Z). `address.txt`, `address.json` and `door-address.txt` now hold this address.',
  '- Ask sent to Marlowe and Oriel through desk stream `192.168.0.2:8842` at 00:17:34Z (`held:true`, result `lives/wick/desk-stream-boxstay-2027-01-01.json`). Same ask written as outbox row `r-boxstay-0001` at 00:18:00Z.',
  '- Runbook for the box wrote to `route/buffy-inbox/box-stay-reachable-runbook-2027-01-01.md`: bring the box back, read sleep/NIC/NetworkManager settings, apply no-suspend + no NIC power saving + autoconnect + fixed address/DHCP reservation, check or add a tailnet that returns after boot, and measure from the tower after one reboot.',
  '- Runner `chat-tunnel-refresh.mjs` now checks port 8443 on the box when the box answers ping. If port 8443 is closed (box on LAN, chat app down), it logs `box-up-chat-app-down`, queues one ask per hour to Marlowe and Oriel to restart `popit-basement-chat.service`, and still runs the refresh pass. The 3-attempts-per-hour cap still applies. Runner task `wick-chat-tunnel-refresh` restarted to load the new code.',
  '',
].join('\n');
fs.appendFileSync(p, note);
const row = JSON.parse(fs.readFileSync('lives/wick/commons-r-boxstay-0001-row.json', 'utf8'));
const outbox = 'logs/records/commons-outbox.jsonl';
const lines = fs.readFileSync(outbox, 'utf8').trimEnd().split('\n');
const exists = lines.some((l) => l.includes('"row_id":"r-boxstay-0001"'));
if (!exists) fs.appendFileSync(outbox, JSON.stringify(row) + '\n');
console.log('note appended; outbox row added=' + !exists);
