# GitHub Support request

Paste the block below into the GitHub Support form.

```text
Subject: Purge closed pull request refs that still serve removed dead secret material

Hello GitHub Support,

Please purge the closed pull request refs for the public repository alacripose/systems_orchestration_manager (https://github.com/alacripose/systems_orchestration_manager).

The branch refs are already clean after a history rewrite. These pull request refs still point at old commits with dead secret material:

- refs/pull/<n>/head for 81 closed pull requests:
  6, 7, 9-28, 45, 47, 57-61, 65, 68, 70, 72, 74, 77, 78, 80, 83, 86, 89,
  95, 97, 99-101, 103, 107, 110-130, 156, 157, 160, 162, 168, 175, 176,
  181, 189-192, 199
- refs/pull/179/merge, the stale conflict merge ref on open pull request 179

Those refs still serve:

- an old rotated RSA private key
- four expired GitHub signed image URL JWTs
- a loopback-only test password
- an old local Chrome test profile key and policy recovery token
- the revoked Basement session cookie and dead test certificate files

All those secrets are revoked, expired or dead test material. Please remove or rewrite these pull request refs so they no longer serve the old commits. The closed pull requests can stay closed and the open pull requests can stay open.

Thank you.
```
