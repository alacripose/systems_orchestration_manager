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

They also carry the ticket path, the ticket source and the ticket digest.

The `push` route still refuses a branch the ticket text does not name.

If free space is too low for a build, stop at the first disk-full line.

Record the target and the free bytes before and after.

## T-RUAN-0037 remove-declared-tree and ala-cities-target scope

The door gained the route `devkit-example remove-declared-tree --path <path> --ticket <id> --proof <file>`.

The route removes one declared tree outside the office root with a ticket and two keys.

It refuses the office root with `remove-declared-tree-refused`.

It refuses any path inside the office root with `remove-declared-tree-office-refused`.

It refuses any `.git` path or tree with `remove-declared-tree-git-refused`.

It refuses a wildcard with `remove-declared-tree-wildcard-refused`.

It refuses a path outside declared roots with `scope-out`.

It refuses a ticket that does not name the project with `ticket-does-not-name-the-project`.

The existing `remove-tree` route still refuses trees outside the office root with `scope-out`.

The scope route `scope --declare` now accepts `--read-only`.

The projects list now declares `F:/ala-cities-target` as a read-only project root.

`list` and `read` answer there when the ticket names `ala-cities-target`.

Writes and proof-based removals refuse a read-only root with `scope-read-only`.

The removal route lists the removed files and reports `files`, `files_named` and `listing_digest`.

If free space is too low for a build, stop at the first disk-full line.

Record the target and the free bytes before and after.
