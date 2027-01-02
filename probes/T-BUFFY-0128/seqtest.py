import sqlite3, os
p = "/srv/basement-chat/probes/T-BUFFY-0128/seqtest.db"
for f in (p, p + "-wal", p + "-shm"):
    if os.path.exists(f):
        os.remove(f)
c = sqlite3.connect(p)
c.execute("CREATE TABLE messages(id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL)")
for i in range(3):
    c.execute("INSERT INTO messages(at, role, content) VALUES('t', 'user', 'hello')")
c.commit()
def reading():
    cnt = c.execute("SELECT count(*) FROM messages").fetchone()[0]
    row = c.execute("SELECT seq FROM sqlite_sequence WHERE name='messages'").fetchone()
    return cnt, (row[0] if row else None)
print("fresh inserted 3: count,seq =", reading())
c.execute("DELETE FROM messages WHERE id = 2")
c.commit()
print("after deleting one row: count,seq =", reading())
# store_clear() as proposed: BEGIN IMMEDIATE; DELETE FROM messages; DELETE FROM sqlite_sequence WHERE name='messages'; COMMIT;
c.execute("BEGIN IMMEDIATE")
c.execute("DELETE FROM messages")
c.execute("DELETE FROM sqlite_sequence WHERE name='messages'")
c.commit()
print("after wipe transaction: count,seq =", reading())
c.execute("INSERT INTO messages(at, role, content) VALUES('t', 'user', 'again')")
c.commit()
print("insert after wipe: count,seq =", reading())
c.close()
for f in (p, p + "-wal", p + "-shm"):
    if os.path.exists(f):
        os.remove(f)
print("scratch db removed")
