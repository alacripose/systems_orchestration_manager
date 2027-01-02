import sqlite3

c = sqlite3.connect("file:/srv/basement-chat/data/chat.db?mode=ro", uri=True, timeout=10)
c.execute("pragma busy_timeout=10000")
print("=== messages 12:18:40-12:22:20 (role, request_id, content head) ===")
for r in c.execute("select id, at, role, origin, request_id, substr(replace(content, char(10), ' '),1,80) from messages where at between '2027-01-02T12:18:40Z' and '2027-01-02T12:22:20Z' order by id"):
    print(" ", r)
print("=== turn t-220c user ===")
for r in c.execute("select id, at, origin, substr(replace(content, char(10), ' '),1,200) from messages where request_id='t-220c474d4de1835da7f60f52' and role='user'"):
    print(" ", r)
for r in c.execute("select state, created_at, updated_at, substr(replace(text, char(10), ' '),1,160) from turns where id='t-220c474d4de1835da7f60f52'"):
    print("  turn:", r)
