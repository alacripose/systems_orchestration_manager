# BASEMENT-0001: the real-world agent chat, delivered where it can be read

Status: running. Named by the owner on 2026-12-08: *"the first deliverable is the real world agent chat
from earlier for me to chat with deepseek about organizing my basement"*.

Project: `projects/basement-chat` in this office. Stack: C++ (Schannel, WinHTTP) and a plain PWA. No
Python, no framework, no external asset.

## Why it exists

The earlier attempt was generated into a temp directory on C: and died with the temp-directory
collision recorded in `logs/authority/2026-12-08-work-in-a-temp-directory-on-c.jsonl`. The Schannel
half had already been measured (`probes/2026-12-08-schannel-tls-probe.cpp`): a TLS 1.2 listener and a
client in one binary, a stable certificate, PEM export. This ticket adds the part a person can use:
routing, a page, history, and the model call.

## The secure-app lesson, in the form this binary can prove

| lesson | how it is carried | measured |
|---|---|---|
| no plain HTTP anywhere | no HTTP listener exists; the TLS acceptor refuses a plain request | `plain-http-refused` |
| transport is real TLS | Schannel TLS 1.2, strong crypto, `Strict-Transport-Security` | `tls-index` over a Schannel client |
| the phone can trust the origin | self-signed root with `subjectAltName = IP:<host>` | `certificate-san` |
| the key never reaches the browser | server-side WinHTTP proxy; key read per request from `secret/deepseek.key` | `deepseek-key-absent` when absent |
| no third-party code | CSP `default-src 'self'` and separate JS/CSS files | served header |
| the client does not trust a server claim | no `verified: true`; fingerprint published and compared by hand | `identity-fingerprint` |
| no path join | a fixed asset table, so traversal is answered by the same 404 | `traversal-absent` |

## Evidence

| artifact | path |
|---|---|
| selftest, 10/10 held | `projects/basement-chat/data/selftest.txt` |
| live banner and certificate | `projects/basement-chat/data/server.log` |
| certificate for the phone | `projects/basement-chat/data/basement-chat-cert.pem` |
| certificate readback | `projects/basement-chat/data/cert-san.txt` |
| signed delivery record | `logs/records/2026-12-08-basement-chat-delivery.signed.json` |

The live checks were made against `https://192.168.0.2:8443`: `/` returned
`200 text/html; charset=utf-8` (2072 bytes), `/identity.json` returned the same SHA-256 the banner
printed (`20179037d739aa5a…f394f8`), `/health` returned `held:true` with `key:false`, and `http://` on
the same port returned no HTTP answer (curl exit 52). The certificate readback gives
`subject=CN=basement-chat`, the same SHA-256, and `san=IP Address=192.168.0.2`.

The outbound half was measured without spending a credit. With a throwaway value in
`secret/deepseek.key`, `POST /api/chat` answered
`status 401: Authentication Fails, Your api key: ****-key is invalid (request_id: 47190b07-…)` wrapped
as `deepseek-refused` (502). That proves the WinHTTP TLS connection, the header block, the status
read, and the error parse all work; the only missing piece is a valid key. The throwaway value was
removed afterwards.

## What is not claimed

- **No model reply has been produced yet.** There is no valid DeepSeek key on this machine, so
  `/api/chat` answers `deepseek-key-absent`, and a throwaway key is refused by the API with 401. The
  path to the API is proven; a real answer is not.
- **No phone has opened it.** The certificate is exported and the SAN is proven by decoding the
  certificate, but installing it on the phone and loading the page was not done from here.
- **No Shokado.** `bto-c` and `skd-val` are not on this host; no shader receipt is claimed.
- **No GitHub ticket.** This office checkout has no remote configured, so the ticket exists as this
  file rather than as a GitHub issue. The branch and pull request wait on the owner.
- **No visual review.** The page was not rendered in a browser from this session; its markup and
  script are served and were read back over TLS, which is not the same as seen.

## Next action

Write the key into `projects/basement-chat/secret/deepseek.key`, open `https://192.168.0.2:8443` on the
phone after installing `data/basement-chat-cert.pem`, and ask it for a first plan. That first reply is
the remaining unproven step.
