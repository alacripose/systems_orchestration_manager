# One fixed name for the route: a decision for Ala

Ticket `RELAY-0002`. Governing law: Colorado. Nothing here is bought, started or subscribed. No money was spent, and none is asked of Buffy.

## The problem in one line

A pinggy free session lasts 60 minutes and picks a new port, so the far end moves under her.

## The options, one line each

| Option | Price | The trade |
|---|---|---|
| ngrok free dev domain | $0 | The name is ngrok's and cannot be renamed, but it is static; ngrok reads every byte, and a static TCP address needs a card on file |
| Pinggy Pro | $2.50/month billed yearly, $3 monthly | Keeps tonight's relay and adds a persistent TCP port and subdomain; Pinggy reads every byte |
| Cloudflare named tunnel | $0 for the tunnel, about $10 to $12 a year for a domain you own | Your own hostname under your own name; Cloudflare reads every byte, and both ends need `cloudflared` for SSH |
| A small public host you rent | About $5/month | Only you hold the name and the bytes; you patch and watch the box yourself |

## What each one means for her side

- The first two keep her mount command and change only the host and port, once.
- The third keeps her key and changes the client, from `sshfs` to `cloudflared` plus `ssh`.
- The fourth moves the files nowhere: it is a second machine, and this one stays behind it.

## The recommendation, and its reason

Option one is the only one that costs nothing and stops the moving port tonight. Option four is the only one with no third party in the path at all. Every option except four puts a company's relay between her key and this disk. That is the whole trade, and it is Ala's to weigh, not mine.
