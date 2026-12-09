.mode line
select id, state, code, attempts, substr(replace(error, char(10), ' '), 1, 160) as err,
       substr(replace(reply, char(10), ' '), 1, 300) as reply
  from turns where id = 't-1796775224-8443';
select role, substr(replace(content, char(10), ' '), 1, 120) as body
  from messages where request_id = 't-1796775224-8443' order by id;
select seq, tool, status, civilian, feeling, feeling_end, substr(replace(pre, char(10), ' '), 1, 80) as pre
  from events where turn = 't-1796775224-8443' order by seq;
