.mode list
.separator ' | '
select id, state, code, attempts, replace(error, char(10), ' ') from turns order by created_at desc limit 6;
