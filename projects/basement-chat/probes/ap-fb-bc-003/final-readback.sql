.mode line
select id, state, code, corrected, substr(replace(reply, char(10), ' '), 1, 200) as reply
  from turns where id = 't-d6875045fdafe92c34';
select id, turn, tool, status, civilian, feeling, feeling_end
  from events order by seq desc limit 2;
select substr(replace(content, char(10), ' '), 1, 150) as row from messages
 where content LIKE 'Buffy · %' order by id desc limit 2;
