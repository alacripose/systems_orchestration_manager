# Open the chat store once for the /health body

`GET /health` opened the chat store twice for one body `[E1]`.
`turn_runtime_json()` and `assignment_runtime_json()` each called `db_open()` and then closed it `[E1]`.
On a busy store the handler could hang while signed reads answered `[E2]`.

This patch opens the store once in the `/health` handler and passes the handle to both functions `[E1]`.
The answer body is the same `[E1]`.

## Measured before the patch

| Row | Kind | Claim |
|---|---|---|
| `E1` | observed evidence | source lines: `/health` calls both helpers, each calling `db_open()` |
| `E2` | observed evidence | signed history read: HTTP 200, 119 rows, 15.06 s |
| `E3` | observed evidence | `/health` timed out at 20 s through the tunnel and on the box |
| `E4` | observed evidence | `g++ -fsyntax-only -std=c++17 -Wall` passed on the patched file |
| `E5` | owner decision | Marlowe and Oriel own the deploy on the box |

Signed `GET /api/history` returned HTTP 200 with 119 rows in 15.06 s at 2026-12-31T09:37:12Z `[E2]`.
`/health` timed out at 20 s through the tunnel and on the box `[E3]`.
`g++ -fsyntax-only -std=c++17 -Wall` passed on the patched file `[E4]`.

Not deployed. Marlowe and Oriel own the deploy on the box `[E5]`.
