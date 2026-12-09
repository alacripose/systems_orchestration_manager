.mode line
select id, state, code, attempts, created_at, updated_at,
       substr(replace(reply, char(10), ' '), 1, 120) as answer
  from turns where created_at >= '2026-12-08T23:28:00Z' order by created_at;
select turn, seq, tool, status, audio, audio_end, audio_end_kind from events
 where turn in (select id from turns where created_at >= '2026-12-08T23:28:00Z') order by turn, seq;
