# T-RUAN-0051 record

## What changed

The `worktree` route gains `--repo`. An empty value keeps the office repository.

A named repository passes through the scope gate. The gate also requires a `.git` directory.

The add and sparse use paths both run against that repository. The answer names the repository.

## Real checks

The real add used `deadlock-model-forge-bridge`. It held on branch `ruan/t051-deadlock-demo`.

The scope refusal `ticket-does-not-name-the-project` held. The `gate-worktree-repo-not-git` refusal held.

The gate passed with zero findings on the ticket. The branch commit uses a signed claim.
