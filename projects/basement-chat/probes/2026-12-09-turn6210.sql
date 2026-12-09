.mode line
select id, state, code, attempts, substr(replace(reply, char(10), ' '), 1, 200) as reply
  from turns where id = 't-1796776210-8443';
select seq, tool, status, civilian, feeling, feeling_end, substr(replace(pre, char(10), ' '), 1, 70) as pre
  from events where turn = 't-1796776210-8443' order by seq;
select role, substr(replace(content, char(10), ' '), 1, 110) as body
  from messages where request_id = 't-1796776210-8443' order by id;
