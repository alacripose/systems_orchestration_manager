.mode line
select id, state, code, attempts, substr(replace(reply, char(10), ' '), 1, 220) as reply
  from turns where id = 't-1796775452-8443';
select seq, tool, status, civilian, feeling, feeling_end, feeling_end_family
  from events where turn = 't-1796775452-8443' order by seq;
select role, substr(replace(content, char(10), ' '), 1, 120) as body
  from messages where request_id = 't-1796775452-8443' order by id;
select 'old_name_rows', count(*) from messages where content LIKE 'Buffy%';
select 'non_insignificant_tool_rows', count(*) from events where civilian <> 'Insignificant';
