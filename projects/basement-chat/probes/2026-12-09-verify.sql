.mode line
select id, state, code from turns order by created_at desc limit 1;
select seq, tool, status, civilian, feeling, feeling_end, feeling_end_family
  from events where turn = (select id from turns order by created_at desc limit 1) order by seq;
select substr(replace(content, char(10), ' '), 1, 120) as row from messages order by id desc limit 4;
select id, state, code, corrected, substr(replace(reply, char(10), ' '), 1, 180) as reply
  from turns where id = 't-d6875045fdafe92c34';
