.mode list
.separator ' | '
select turn, seq, id, tool, status, audio, audio_end, audio_end_kind
  from events
 where turn in ('t-4b0204978844909de0','t-89a8d298d28f0fade6','t-e05e8d874ce39db59f','t-d4ce546b7362928bb8')
 order by turn, seq;
