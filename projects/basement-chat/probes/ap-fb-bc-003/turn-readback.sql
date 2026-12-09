-- Read-back of the persisted turn store: the count of turns that still carry a sentence this worker wrote, and
-- then every turn's end state with its text. Run with: sqlite3 data/chat.db < turn-readback.sql
.mode list
.separator ' | '
select 'invented_text_rows', count(*) from turns
 where error like '%admits warm%' or error like '%six empty answers%' or code = 'model-admission-refused';
select id, state, code, coalesce(late_error,'-'), replace(error, char(10), ' ') from turns order by created_at;
