# T-SABLE-0038: prose rewrite that clears the gate

The gate refused T-SABLE-0037 at head `9d150c3548a8ea37141373dbe9f4499f7427bd6a`. That 0037 refusal reported 486 findings across eight files and 364 strings. The count 486 and string count 364 come from that gate report.

Sable clears these rules:

- `paragraph-budget`. Keep three sentences per paragraph.
- `sentence-budget`. Keep 18 words per sentence.
- `passive-voice`. Name the actor.
- `no-semicolon`. Split into two sentences.
- `no-dash`. Remove outside-quote dashes.
- `read-aloud: symbol` and `read-aloud: spacing`. Fix symbols and spacing.
- `number-unsourced`. Give every number its source.
- Banned filler and meta text. Remove filler and text about the text.

Sable works one file at a time in document order. Sable keeps every verbatim quote character for character. And records one exception row when a quote trips a rule.

Sable runs one gate at the end over the full branch prose.

Attribution work waits for a passing gate.
