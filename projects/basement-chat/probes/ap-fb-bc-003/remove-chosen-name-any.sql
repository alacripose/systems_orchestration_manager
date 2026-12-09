-- Any remaining row that starts with a single capitalised word before the state is a name this harness chose.
-- A row that starts with a state carries a space before its ` · `, so the pattern is exact.
UPDATE messages
   SET content = substr(content, instr(content, ' · ') + 3)
 WHERE instr(content, ' · ') > 0
   AND substr(content, 1, instr(content, ' · ') - 1) GLOB '[A-Z]*'
   AND substr(content, 1, instr(content, ' · ') - 1) NOT GLOB '* *'
   AND substr(content, 1, instr(content, ' · ') - 1) NOT LIKE '%(%';
.mode list
select 'left_with_a_leading_word', count(*) from messages
 where instr(content, ' · ') > 0
   AND substr(content, 1, instr(content, ' · ') - 1) GLOB '[A-Z]*'
   AND substr(content, 1, instr(content, ' · ') - 1) NOT GLOB '* *'
   AND substr(content, 1, instr(content, ' · ') - 1) NOT LIKE '%(%';
select 'rows_with_an_empty_actor', count(*) from events where civilian = '';
