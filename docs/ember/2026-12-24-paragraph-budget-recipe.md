# Paragraph-budget repair recipe

T-EMBER-0014 repaired the paragraph-budget rule on rejected prose files. The T-0014 run split long paragraphs at safe sentence seams. The `split_guard` stayed active for each change.

## The rule

The pinned gate caps each paragraph at three sentences. A paragraph with four sentences fails the `paragraph-budget` rule. The repair breaks paragraphs and keeps every sentence whole.

## Split rules

- Break between sentences only, at a topic shift or a natural turn.
- Keep a condition with the sentence it governs. The words `only if`, `unless` and `before` mark a condition.
- Skip any break next to a sentence that holds `only if`, `unless` or `before`.
- Do not start a chunk with a heading, quote, table or list marker.
- Do not cut a sentence to fit a budget.
- Check marker counts before and after each file.

## Guard

`split_guard` refuses a sentence drop that raises `paragraph-budget`. The guard also refuses any higher sentence or paragraph finding count.

The T-0014 paragraph repair kept the sentence count level. The T-0014 run let every accepted change pass the guard.

## Results

The wider run took 220 rejected files. The grouping kept 220 files and placed 197 in the `paragraph-budget` group. The group start count was 197 files.

The `paragraph-budget` group fell from 169 to 51 after repair. The same group compares 169 before with 51 after.

The repair accepted 52 files from that group and skipped 129 `no-pb-drop` files. The same skip list held 129 files, plus 14 `other-rule` files and 2 `marker` files. The accepted files held 52 entries, and the skip list held 14 `other-rule` files and 2 `marker` files.

The full repository scan moved total findings from 8129 to 8011. The same scan shows 8129 before and 8011 after. It moved `paragraph-budget` from 571 to 453, and the same scan shows 571 before and 453 after.

The `sentence-budget` count stayed level at 727 before and at 727 after. The same runner read 400 files before and 400 files after.

## Stream log

The T-EMBER-0014 stream run used port 8790. Port 8790 wrote the T-0014 log in the T-EMBER-0011 probes tree, and T-EMBER-0011 holds the path `probes/T-EMBER-0011/stream-8790.log`.

The T-EMBER-0014 stream log and T-0014 log hold two lines. The first line names the desk-door digest. The second line names the loopback surface and its lifetime.

```text
desk-door blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498
streaming surface on 127.0.0.1:8790 session_id=desk-17604-1798077629374 (plain-loopback, not tls: frames are signed but the channel is not encrypted. signed frames. ttl 120000ms)
```

The run covered 52 changed prose files and read 3103 findings. The same run reports 3103 findings at the baseline floor. The gate recorded a refusal on existing baseline findings.
