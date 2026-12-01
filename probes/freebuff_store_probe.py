import sqlite3, glob, os, json, datetime

base = os.path.expanduser('~/.config/freebuff-desktop/projects')
for p in sorted(glob.glob(os.path.join(base, '*', 'desktop-v2.db')), key=os.path.getmtime, reverse=True):
    name = os.path.basename(os.path.dirname(p))
    try:
        con = sqlite3.connect('file:%s?mode=ro' % p.replace('\\', '/'), uri=True)
        cur = con.cursor()
        tables = [r[0] for r in cur.execute("select name from sqlite_master where type='table'")]
        msgs = cur.execute('select count(*) from messages').fetchone()[0] if 'messages' in tables else -1
        th = cur.execute('select count(*) from threads').fetchone()[0] if 'threads' in tables else -1
        last = cur.execute('select max(ts) from messages').fetchone()[0] if msgs > 0 else None
        lasts = datetime.datetime.fromtimestamp(last/1000).strftime('%Y-%m-%d %H:%M') if last else '-'
        print('%-70s msgs=%-7d threads=%-4d last_msg=%s' % (name, msgs, th, lasts))
        con.close()
    except Exception as e:
        print('ERROR %s: %s' % (name, e))
