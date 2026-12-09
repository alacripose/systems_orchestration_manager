-- Old rows carried a name this harness no longer uses, and a feeling the harness mapped from the exit code. The
-- name is corrected to the one the family naming record yields; the feeling was never declared by the bearer, so
-- it is recorded as undeclared instead of staying a word the harness invented.
UPDATE messages
   SET content = 'Insignificant · undeclared (no wheel state declared) · ' ||
                 substr(content, instr(content, ') · ') + 4)
 WHERE content LIKE 'Buffy · %' AND instr(content, ') · ') > 0;
UPDATE events SET civilian = 'Insignificant', feeling = 'undeclared',
                  feeling_family = 'no wheel state declared'
 WHERE civilian IS NULL OR civilian = '' OR civilian = 'Buffy';
UPDATE events SET feeling_end = 'undeclared', feeling_end_family = 'no wheel state declared'
 WHERE feeling_end IN ('satisfied', 'frustrated', 'apprehensive');
.mode list
select 'messages_with_old_name', count(*) from messages where content LIKE 'Buffy%';
select 'events_with_old_name', count(*) from events where civilian = 'Buffy';
