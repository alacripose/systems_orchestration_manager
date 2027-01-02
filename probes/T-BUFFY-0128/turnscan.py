import sqlite3
c = sqlite3.connect("file:/srv/basement-chat/data/chat.db?mode=ro", uri=True, timeout=8)
c.execute("pragma busy_timeout=8000")
print("turns created since 11:30 (id, state, created, updated, attempts, text 90):")
for r in c.execute("select id, state, created_at, updated_at, attempts, substr(replace(text, char(10), ' '),1,90) from turns where created_at >= '2027-01-02T11:30:00Z' order by created_at"):
    print(" ", r)
print("user messages since 11:30 mentioning scan words:")
for r in c.execute("select id, at, substr(replace(content, char(10), ' '),1,110) from messages where at >= '2027-01-02T11:30:00Z' and role='user' and (content like '%commons-account%' or content like '%hearth-commons%' or content like '%chat-tunnel%' or content like '%wick-account%' or content like '%genealogy-albums%' or content like '%camcorder%' or content like '%8444%') order by id"):
    print(" ", r)
