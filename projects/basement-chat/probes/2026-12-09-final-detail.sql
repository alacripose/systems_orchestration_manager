.mode line
select id, state, code, attempts, substr(replace(reply, char(10), ' '), 1, 240) as reply
  from turns where id = 't-1796775357-8443';
select seq, tool, status, civilian, feeling, feeling_end, feeling_end_family
  from events where turn = 't-1796775357-8443' order by seq;
select role, substr(replace(content, char(10), ' '), 1, 130) as body
  from messages where request_id = 't-1796775357-8443' order by id;
select 'any_old_name_in_messages', count(*) from messages where content LIKE 'Buffy%';
