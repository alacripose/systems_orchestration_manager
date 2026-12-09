# FBDH-002 publication, 2026-12-09

- Repository: `alacripose/basement-chat`, public, created from the project subtree of the office worktree.
- `main`: `aff284dbb0826e3757f0643115c53dbae22fa0ec` (the project before FBDH-002).
- Branch: `fbdh-002-desk-session-collab-origin`, head `2ec5b119d30c0153639df8aeae4493ad4657f441` (the sync commit on top of `4ef14fa`).
- Pull request: https://github.com/alacripose/basement-chat/pull/1.
- CI: run `48228768303` (pull_request) success 27s; run `48228760526` (push) success 25s.
- Office branch: `fbdh-002-desk-session-collab-origin`, commits `556ceb2` (FBDH-002 code),
  `f34ebe0` (live install evidence), `759162c` (portable gate), in worktree
  `F:/Documents/systems_orchestration_manager`.
- Ticket: https://github.com/alacripose/secure-shell-restore/issues/13, updated with the live proof.

The split was made with `git subtree split --prefix=projects/basement-chat`; the published tree is
the project, not the office. The office repository has no remote, and `secure-shell-restore` is the
`secure_shell_v2` project, so a new repository is the only place the project branch can land.
