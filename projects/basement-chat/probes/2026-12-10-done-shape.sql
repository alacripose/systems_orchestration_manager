.timeout 8000
.header on
.mode column
select sum(case when lower(reply) like '%i will%' or lower(reply) like '%i will' or instr(lower(reply),'i''ll')>0 or lower(reply) like '%let me%' or lower(reply) like '%next i%' or lower(reply) like '%now i%' then 1 else 0 end) promise_done,
       count(*) n from turns where state='done';
select substr(replace(t.reply,char(10),' '),-140) tail, coalesce(e.n,0) acts
  from turns t left join (select turn,count(*) n from events group by turn) e on e.turn=t.id
 where t.state='done' and e.n is null order by t.created_at desc limit 10;
