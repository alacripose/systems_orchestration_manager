# Checks

## T-RUAN-0036 cone-add and push

The door gained the route `devkit-example cone-add --branch <branch> --directory <directory> --ticket <id>`.

The route accepts `--dir` and `--path` as aliases for the directory.

The optional `--worktree` or `--root` flag names the worktree.

The directory must be a relative path inside the repository root.

It must also be a tree at `HEAD`.

The route calls `git sparse-checkout add` and never `sparse-checkout set`.

It returns the cone list read back after the act as `cone` and `cone_list`.

The refusals are `cone-add-ticket-absent`, `cone-add-not-a-directory` and `cone-add-outside-cone-scope`.

Every refusal names the branch and the ticket text it read.

The door `push` route now reads the pushed worktree ticket `tickets/<id>.md` first.

It falls back to the office ticket only when the worktree has none.

The `push` answer and refusals carry the branch searched and the ticket text.

They also carry the ticket path, ticket source and ticket digest.

The `push` route still refuses a branch the ticket text does not name.

If free space is too low for a build, stop at the first disk-full line.

Record the target and the free bytes before and after.
