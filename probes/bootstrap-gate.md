# The legal bootstrap for the gate, quoted by clause

Ticket READ-0007. Contract revision 1.0, digest blake3:2997933a83240246928cad917362b2704ff517ff1ac9fe6d2eec9dbd43d75060. Governing law is Colorado.

## The loop

Nothing can merge because the gate is not on main.
The gate is on branch emb/gate-0001, which is PR 22.
Merging the gate is a merge, so it needs a gate, and there is none on main.

## What the clauses say

Line 1061 names the acts that need a separately recorded Owner approval.
It names them unless the Owner has set a more specific standing authorization.

Line 1063 names merging into a protected or release branch.
Measured on 2026-12-13: this repository carries no protection rule on main.
The GitHub API answered 403, because branch protection is not offered on a free private repository.
Measured also: no release branch exists and no tag names a release.
So line 1063 does not name this main by its two words.

Line 1068 keeps the visibility as it is.
Line 1072 and line 1073 keep the history and the audit records.
None of the three is touched by a bootstrap merge.

## The bootstrap that the contract allows

One merge, made by the Owner on the GitHub surface, and recorded before it happens.
That merge brings the gate arm to main, so every merge after it can pass the gate.
It is the one merge the gate cannot carry, because the gate is the thing it delivers.
The record is a row in logs/authority with the Owner words, the pull request number, the head commit and the base commit.

## The shortest thing the Owner must say

I approve merging the gate into main myself, as the bootstrap.

Anything shorter than that, such as a bare yes, leaves the act unnamed, and line 1061 asks for the act.
The sentence names the act, the target and the reason, so the row can carry it without a second question.