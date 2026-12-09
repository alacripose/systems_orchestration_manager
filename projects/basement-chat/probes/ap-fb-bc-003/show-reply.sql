.mode line
select id, state, substr(replace(reply, char(10), ' '), 1, 400) as reply
  from turns where id in ('t-e55961d86ca78b0e76','t-377f2103f5b0830190');
select role, substr(replace(content, char(10), ' '), 1, 120) as body
  from messages
 where request_id in ('t-e55961d86ca78b0e76','t-377f2103f5b0830190')
 order by id;
