.mode list
.separator ' | '
select t.id, t.state, e.id as event, e.tool, e.status, e.audio, e.audio_kind, e.audio_end, e.audio_end_kind
  from turns t left join events e on e.turn = t.id
 where t.created_at >= '2026-12-08T23:35:00Z'
 order by t.created_at, e.seq;
