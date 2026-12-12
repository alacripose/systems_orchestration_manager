# Signed session in the page

The server below runs the build Hollis wrote. It answered over verified TLS.

```
server    https://127.0.0.1:8444
identity  8c55212bef4d45ae074023431a4277171c20bb3b74e0d90afb08fa9bee95c6fb
```

The browser runs headless Edge. It trusts one certificate key through a public key pin. No window opened, and the real pointer did not move.

```
driver   msedge --headless=new --remote-debugging-port=9227
pin      6zZE2nGuOTPtc0nHxBOz7RKqGNV1HtgoIzbqtpoqdrM=
```

## The account

This build makes an account on one page, `/sign-up`. No other page does.

The form carries `username`, `password` and `confirm`. It posts to `/sign-up`. It loads `./sign.js` first.

`sign.js` runs at page load. It makes an Ed25519 pair and keeps it in `localStorage`.

Then it posts the public key to `/api/session/key`, signed. Its submit handler waits for that key to register.

First reading of the page:

```
{"title":"Sign up - Basement Chat","hasForm":true,"key":"present"}
```

`key present` means the pair existed before any submit.

Then the run set the three fields and pressed the form's own button:

```
{"clicked":true,"user":"Hollis"}
```

## What the page holds

```
{"href":"https://127.0.0.1:8444/","title":"Basement Chat",
 "me_status":200,"me":"{\"username\":\"Hollis\",\"role\":\"owner\"}"}
```

The page's own signed `fetch('/api/me')` answered. A signed request is the only kind that route accepts. So the session signs.

The cookie comes from the browser's own cookie store:

| name | domain | path | httpOnly | secure | sameSite | sourcePort |
|---|---|---|---|---|---|---|
| `basement_session` | loopback | `/` | yes | yes | `Strict` | `8444` |

The value is hex characters. This record does not print it, because it is a secret. It is `httpOnly`, so `document.cookie` reads empty in the page.

## The frame

| path | bytes | digest |
|---|---|---|
| `captures/2026-12-12-civilians/01-signed-in-hollis.png` | `21880` | `blake3:697f1cc9cc390a4841b08321e9a29a216b886126164d8fe4ab47247910d626ac` |

Time of capture:

```
2026-12-12 01:22:39 -0700
```

## One refusal

`prove-write` reads its input as text. A PNG is not text. The gate refused by name:

```
REFUSED stdin-read-failed: stream did not contain valid UTF-8
```

So the frame reached the project by a byte copy. The door hashed the copy afterwards. That digest is the file in the project.
