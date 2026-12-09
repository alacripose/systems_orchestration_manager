.mode line
select id, state, code, attempts, created_at,
       substr(replace(text, char(10), ' '), 1, 45) as ask,
       substr(replace(reply, char(10), ' '), 1, 160) as answer,
       (select count(*) from events e where e.turn = turns.id) as calls
  from turns order by created_at desc limit 8;
