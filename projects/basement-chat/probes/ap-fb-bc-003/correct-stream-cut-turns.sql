-- One turn ended on "the reply could not be read as a message" although the body had the model's own words in
-- it. The words are kept beside the real stream failure, so the page shows them and states the cut once, quietly.
-- t-79747567be7e1dad9a is not touched: its body carried "content":null, so no words of the model exist there.
UPDATE turns
   SET reply = substr(error, instr(error, char(34) || 'content' || char(34) || ':' || char(34)) + 11),
       corrected = 'kept the model''s own streamed words beside the real stream failure'
 WHERE id = 't-d6875045fdafe92c34'
   AND (reply IS NULL OR reply = '')
   AND error LIKE '%' || char(34) || 'content' || char(34) || ':' || char(34) || '%';
.mode line
select id, state, code, substr(replace(reply, char(10), ' '), 1, 240) as reply, corrected
  from turns where id = 't-d6875045fdafe92c34';
