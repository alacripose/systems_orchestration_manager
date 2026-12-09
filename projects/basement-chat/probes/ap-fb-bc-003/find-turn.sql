.mode line
select id, state, code, created_at, substr(replace(text, char(10), ' '), 1, 80) as words,
       (select count(*) from events e where e.turn = turns.id) as calls
  from turns
 where text like '%five calls%' or text like '%Use the sh tool once%'
 order by created_at desc limit 6;
