# basement-chat

Basement Chat is the family agent chat. A TLS-only server on the office machine serves a phone-first page. The page talks to DeepSeek about organizing the basement.

The office keeps this copy under F:.

## Run

```sh
build.cmd
basement-chat.exe --host 192.168.0.2 --port 8443
```

The banner prints the origin, the certificate path and its digest. `--host` defaults to the loopback address, so the server stays local unless the operator names the interface. The server has no plain-HTTP listener.

A plain request on the TLS port gets no HTTP answer (`plain-http-refused`).

## Put it on the phone

1. Copy `data/basement-chat-cert.pem` to the phone.
2. Install it as a CA. On Android, open Settings, Security, Encryption and credentials, then Install a certificate, then CA certificate.
3. On iOS, mail or AirDrop the file and install the profile. Then enable full trust under Settings, General, About, Certificate Trust Settings.
4. Open the phone URL from the run command. The certificate carries the host address in `subjectAltName`. The name matches and the page loads without a warning once the phone trusts the certificate.

The server generates the certificate on first run for the `--host` address.
It generates a new certificate when that address changes.
A stale certificate is worse than none because the phone trusts it and still refuses the name.

## The DeepSeek key

The key stays on this machine.
Write it, and nothing else, into:

```
secret/deepseek.key
```

The server reads the key per request, so a running server picks it up without a restart.
The server never writes the key to the page, the log or the conversation file.
Until the file exists the page shows one setup card and the API answers `deepseek-key-absent`.

## What the page can and cannot prove

- The page refuses to run on anything but `https:` (`origin-not-https`).
- The server sends a CSP that allows no third-party script, style or connection.
- `/identity.json` publishes the certificate fingerprint that the page shows in the footer. The server prints the same value at startup, so a person can compare them.
- The page cannot prove its own certificate to itself. The installed certificate and the compared fingerprint are the evidence. The page makes no `verified: true` claim.

## Connection states

The page uses three plain connection states: `checking`, `server is busy` and `offline`. The page shows the next try as a countdown in seconds. A held health request that reaches the time limit shows `server is busy`, and a refused connection shows `offline`.

## Routes

| Route | Answer |
|---|---|
| `GET /` | app shell |
| `GET /health` | health status and key state |
| `GET /identity.json` | fingerprint and origin, no-store |
| `GET /api/history` | stored conversation, last 100 rows |
| `POST /api/chat` | reply and timestamp |
| `POST /api/clear` | clear confirmation |

The browser sends only the new message, and the server writes one JSON object per line to `data/chat.jsonl`.
The server keeps the history the model sees in its own file.
A client cannot rewrite the transcript by posting a doctored message array.

## Selftest

```sh
basement-chat.exe selftest
```
