# The three questions, answered by clause

Ticket `RELAY-0004`. Contract revision 1.0, digest `blake3:2997933a83240246928cad917362b2704ff517ff1ac9fe6d2eec9dbd43d75060`, read through the door. Governing law: Colorado. These are not questions for Ala. The contract answers them, and this file quotes the lines.

## One. The 27 secrets in the history

What the contract says:

- Line 805: "Credentials, signing keys, access tokens, session cookies, private keys, recovery codes, and similar material are restricted information."
- Line 811: "Commit secrets." is a thing the Agent must not do.
- Line 818: "If a secret is exposed, the Agent must stop the affected operation and report the exposure immediately."
- Line 820: "The Owner or designated human operator must determine revocation, rotation, and notification actions."
- Line 596: "Preserve the source and revision history."
- Line 1072, under clause 51: "Deleting or overwriting shared data." requires a separately recorded Owner approval.
- Line 1073, under clause 51: "Removing audit records." requires the same.

What is allowed, and done: the exposure is reported here with its seven commits and its paths. No new secret may be committed, and the secrets gate stays as the instrument that refuses one.

What the contract forbids me to do without the Owner: rewrite the history (lines 596, 1072, 1073) and decide rotation or notification (line 820). Nothing in the history was rewritten, no credential was rotated, and no audit row was removed.

## Two. The two draft prose files

What the contract says:

- Line 985: "The Agent must not silently turn a recommendation into a legal obligation or a hypothesis into project canon."
- Line 987: "A project-state statement contradicted by the authoritative sweep or source must be withdrawn and corrected."
- Line 1055: "Repairing failures within the authorized scope." is work that "do not require separate Owner approval for every individual operation when the ticket explicitly grants the relevant capability".
- Clause 51, lines 1063 to 1075, does not list editing a draft for prose budgets.

So: correcting the two drafts is allowed inside the ticket, and no Owner approval is required for it. That act is done: ticket PROSE-0003 carries the rewrite, and the pinned gate reports pass with zero findings on both files.

## Three. The repository's visibility

What the contract says:

- Line 1068, under clause 51: "Changing repository visibility." requires a separately recorded Owner approval.
- Line 1063, under the same clause: "Merging into a protected or release branch." requires the same.
- Line 875: "The Owner must approve public release and deployment."

So: the repository stays private, and no merge into `main` happens, until an Owner approval is recorded. The gate's refusals stand as the instrument, and the door now reads a pull request without ever writing one.

## The line that governs all three

Line 1061: "The following require a separately recorded Owner approval unless the Owner has expressly established a more specific standing authorization". Absent that record, the three acts above wait, and the acts the contract does allow are done.
