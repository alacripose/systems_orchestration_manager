.mode line
select id, state, code, attempts, substr(replace(reply, char(10), ' '), 1, 160) as reply
  from turns order by created_at desc limit 1;
select seq, tool, status, civilian, feeling, feeling_end
  from events where turn = (select id from turns order by created_at desc limit 1) order by seq;
select role, substr(replace(content, char(10), ' '), 1, 110) as body
  from messages where request_id = (select id from turns order by created_at desc limit 1) order by id;
