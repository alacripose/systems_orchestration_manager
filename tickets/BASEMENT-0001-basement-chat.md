# BASEMENT-0001: the real-world agent chat a person can read

Status: running. The owner named it on December 8:

```
"the first deliverable is the real world agent chat from earlier for me to chat with deepseek about organizing my basement"
```

Project: `projects/basement-chat` in this office. Stack: C++ (Schannel, WinHTTP) and a plain PWA. No
Python, no framework, no external asset.

## Why it exists

The earlier attempt wrote into a temp directory on C: and died from a temp-directory collision. The Schannel half ran earlier and produced a stable certificate and PEM export. This ticket adds the part a person can use: routing, a page, history and the model call.

| Record | Path and detail |
|---|---|
| Temp-directory collision | `logs/authority/2026-12-08-work-in-a-temp-directory-on-c.jsonl` |
| Schannel probe | `probes/2026-12-08-schannel-tls-probe.cpp`, TLS 1.2 listener and client in one binary |

## The secure-app lesson, in the form this binary can prove

| lesson | how the binary carries it | measured |
|---|---|---|
| no plain HTTP anywhere | no HTTP listener exists, and the TLS acceptor refuses a plain request | `plain-http-refused` |
| transport is real TLS | Schannel TLS 1.2, strong crypto, `Strict-Transport-Security` | `tls-index` over a Schannel client |
| the phone can trust the origin | self-signed root with `subjectAltName = IP:<host>` | `certificate-san` |
| the key never reaches the browser | server-side WinHTTP proxy reads the key per request from `secret/deepseek.key` | `deepseek-key-absent` when absent |
| no third-party code | CSP `default-src 'self'` and separate JS/CSS files | served header |
| the client does not trust a server claim | no `verified: true`, and a hand check compares the published fingerprint | `identity-fingerprint` |
| no path join | a fixed asset table, so the same 404 answers traversal | `traversal-absent` |

## Evidence

| artifact | path |
|---|---|
| selftest, 10/10 held | `projects/basement-chat/data/selftest.txt` |
| live banner and certificate | `projects/basement-chat/data/server.log` |
| certificate for the phone | `projects/basement-chat/data/basement-chat-cert.pem` |
| certificate readback | `projects/basement-chat/data/cert-san.txt` |
| signed delivery record | `logs/records/2026-12-08-basement-chat-delivery.signed.json` |

The live checks ran against the TLS origin:

| Check | Answer |
|---|---|
| Target | `https://192.168.0.2:8443` |
| `/` | `200 text/html; charset=utf-8` (2072 bytes) |
| `/identity.json` | The same SHA-256 the banner printed (`20179037d739aa5a…f394f8`) |
| `/health` | `held:true` with `key:false` |
| `http://` on the same port | No HTTP answer (curl exit 52) |
| Certificate readback | `subject=CN=basement-chat`, the same SHA-256, `san=IP Address=192.168.0.2` |

The outbound half ran without spending a credit, using a throwaway value in `secret/deepseek.key`. `POST /api/chat` answered with an error status and an invalid-key message, wrapped as `deepseek-refused`. That proves the WinHTTP TLS connection, header block, status read and error parse.

| Item | Detail |
|---|---|
| Throwaway request | `status 401: Authentication Fails, Your api key: ****-key is invalid (request_id: 47190b07-…)` |
| Wrapped error | `deepseek-refused` (502) |
| Missing piece | A valid key |
| Cleanup | The test removed the throwaway value afterwards. |

## What is not claimed

- No model reply yet: this machine has no valid DeepSeek key. The `/api/chat` endpoint answers `deepseek-key-absent`, and the API rejects a throwaway key with an error status. The code proves the path to the API, but no real answer exists.
- No phone has opened the page yet. The office exported the certificate and proved the SAN by decoding the certificate. Installing it on the phone and loading the page remains undone from here.
- No Shokado: `bto-c` and `skd-val` are not on this host. The ticket claims no shader receipt.
- No GitHub ticket: this office checkout has no remote configured. The ticket lives in this file instead of a GitHub issue. The branch and pull request wait on the owner.
- No visual review: this session did not render the page in a browser. The server serves the markup and script over TLS. The readback differs from seeing the page.

## Next action

Write the key into `projects/basement-chat/secret/deepseek.key` and install `data/basement-chat-cert.pem` on the phone. Then open the chat URL from the table below and ask for a first plan. That first reply is the remaining unproven step.

| Item | Value |
|---|---|
| Chat URL | `https://192.168.0.2:8443` |
| Certificate | `data/basement-chat-cert.pem` |
