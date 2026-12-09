-- The name is chosen with the state: a call carries the wheel's most specific label for the state the bearer
-- declared. Rows that carry the old fixed name or a mapped feeling are corrected to "unnamed" and "undeclared",
-- because no state was declared for them and the wheel therefore yielded no name.
UPDATE messages
   SET content = 'unnamed · undeclared (no wheel state declared) · ' ||
                 substr(content, instr(content, ') · ') + 4)
 WHERE content LIKE 'Insignificant · %' AND instr(content, ') · ') > 0;
UPDATE events SET civilian = 'unnamed', feeling = 'undeclared',
                  feeling_family = 'no wheel state declared'
 WHERE civilian = 'Insignificant';
UPDATE events SET feeling_end = 'undeclared', feeling_end_family = 'no wheel state declared'
 WHERE feeling_end IN ('satisfied', 'frustrated', 'apprehensive', 'Thoughtful', 'Playful');
.mode list
select 'fixed_name_rows', count(*) from events where civilian = 'Insignificant';
select 'old_name_rows', count(*) from messages where content LIKE 'Buffy%' OR content LIKE 'Insignificant%';
