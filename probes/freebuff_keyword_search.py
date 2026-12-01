import sqlite3, glob, os, json, datetime

base = os.path.expanduser('~/.config/freebuff-desktop/projects')
kw = os.environ.get('FB_KW', '')
print('keyword:', repr(kw))
for p in sorted(glob.glob(os.path.join(base, '*', 'desktop-v2.db')), key=os.path.getmtime, reverse=True):
    name = os.path.basename(os.path.dirname(p))
    try:
        con = sqlite3.connect('file:%s?mode=ro' % p.replace('\\', '/'), uri=True)
        cur = con.cursor()
        rows = cur.execute("""
            SELECT t.id, t.title, COUNT(*) hits, MAX(m.ts) last_ts
            FROM messages m JOIN threads t ON t.id = m.thread_id
            WHERE m.parts_json LIKE ?
            GROUP BY t.id ORDER BY hits DESC LIMIT 5
        """, ('%' + kw + '%',)).fetchall()
        if rows:
            print('== %s' % name)
            for tid, title, hits, last_ts in rows:
                ts = datetime.datetime.fromtimestamp(last_ts/1000).strftime('%Y-%m-%d %H:%M') if last_ts else '-'
                print('   hits=%-5d %s | %s | %s' % (hits, ts, tid, (title or '')[:80]))
        con.close()
    except Exception as e:
        print('ERROR %s: %s' % (name, e))
