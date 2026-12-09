-- Four tool rows were stored between the two deployments of 2026-12-08 with the civilian on its own line, so the
-- page showed only "Buffy · satisfied (…)" and the act vanished. This merges that first line with the act line.
-- The window is the exact minutes between the two installs, so the correct rows before and after are untouched.
UPDATE messages
   SET content = substr(content, 1, instr(content, char(10)) - 1) || ' · ' || substr(content, instr(content, char(10)) + 1)
 WHERE content LIKE 'Buffy · %'
   AND instr(content, char(10)) > 0
   AND at >= '2026-12-08T23:44:00Z' AND at < '2026-12-08T23:49:00Z'
   AND (substr(content, instr(content, char(10)) + 1) LIKE 'sh %'
     OR substr(content, instr(content, char(10)) + 1) LIKE 'desktop %'
     OR substr(content, instr(content, char(10)) + 1) LIKE 'read_file %'
     OR substr(content, instr(content, char(10)) + 1) LIKE 'list_dir %'
     OR substr(content, instr(content, char(10)) + 1) LIKE 'write_file %');
.mode line
select at, substr(content, 1, 140) as row from messages
 where content LIKE 'Buffy · %' order by id desc limit 6;
