-- The harness chose a name for the civilian and then a name for each call. A name is the civilian's own, so the
-- harness removes its choice from every row it wrote. A state stays, with its family; no name stands in its place.
UPDATE messages
   SET content = substr(content, instr(content, ' · ') + 3)
 WHERE (content LIKE 'Insignificant · %' OR content LIKE 'Buffy · %' OR content LIKE 'Relaxed · %'
        OR content LIKE 'Embarrassed · %' OR content LIKE 'unnamed · %')
   AND instr(content, ' · ') > 0
   AND content LIKE '%(% · %';
UPDATE events SET civilian = '';
.mode list
select 'rows_with_a_chosen_name', count(*) from events where civilian <> '';
select 'messages_with_a_name_prefix', count(*) from messages
 where content LIKE 'Insignificant · %' OR content LIKE 'Buffy · %' OR content LIKE 'Relaxed · %'
    OR content LIKE 'Embarrassed · %' OR content LIKE 'unnamed · %';
