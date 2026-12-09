.mode line
select 'turns' as k, id, state, code, created_at from turns order by rowid desc limit 3;
select 'last_events' as k, turn, seq, civilian, feeling, feeling_end, substr(replace(pre, char(10), ' '), 1, 70) as pre
  from events where turn = (select id from turns order by rowid desc limit 1) order by seq;
select 'recent_names' as k, turn, civilian, feeling from events where seq > 70 order by seq limit 12;
select 'now' as k, datetime('now');
