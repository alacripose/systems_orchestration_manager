import os, time
HZ = os.sysconf('SC_CLK_TCK')
up = float(open('/proc/uptime').read().split()[0])
now = time.time()
boot = now - up

def rd(p):
    try:
        return open(p, 'rb').read().decode('utf-8', 'replace')
    except Exception:
        return ''

def stat(pid):
    s = rd('/proc/%s/stat' % pid)
    i = s.rfind(')')
    f = s[i + 2:].split()
    return {'state': f[0], 'ppid': int(f[1]), 'pgrp': int(f[2]), 'session': int(f[3]), 'start': boot + int(f[19]) / HZ}

def env(pid):
    raw = rd('/proc/%s/environ' % pid).split('\0')
    keep = []
    for kv in raw:
        k = kv.split('=', 1)[0]
        if k in ('SSH_CONNECTION', 'SSH_TTY', 'SSH_CLIENT', 'USER', 'LOGNAME', 'PWD', 'TERM', 'SUDO_USER'):
            keep.append(kv[:160])
    return ' '.join(keep)

def chain(pid, depth=10):
    for _ in range(depth):
        if pid <= 1:
            break
        st = stat(str(pid))
        cmd = rd('/proc/%d/cmdline' % pid).replace('\0', ' ').strip()
        cg = rd('/proc/%d/cgroup' % pid).strip().splitlines()
        lu = rd('/proc/%d/loginuid' % pid).strip()
        print("   pid=%d ppid=%d sess=%d cgroup=%s loginuid=%s started=%s comm=%s args=%s" % (
            pid, st['ppid'], st['session'], (cg[0] if cg else '')[:60], lu,
            time.strftime('%FT%TZ', time.gmtime(st['start'])), rd('/proc/%d/comm' % pid).strip(), cmd[:140]))
        print("     env: " + env(pid))
        pid = st['ppid']

print("now", time.strftime('%FT%TZ', time.gmtime(now)), "boot", time.strftime('%FT%TZ', time.gmtime(boot)))
procs = [p for p in os.listdir('/proc') if p.isdigit()]
out = []
for p in procs:
    try:
        st = stat(p)
    except Exception:
        continue
    if st['state'] != 'D':
        continue
    cmd = rd('/proc/%s/cmdline' % p).replace('\0', ' ').strip()
    out.append((int(p), st, cmd))
print("D_count", len(out))
for pid, st, cmd in sorted(out):
    print("D pid %d started %s etimes %.0f cmd: %s" % (pid, time.strftime('%FT%TZ', time.gmtime(st['start'])), now - st['start'], cmd[:180]))
    print("   env: " + env(pid))
    chain(st['ppid'])
print("--- sshd processes ---")
for p in procs:
    try:
        st = stat(p)
    except Exception:
        continue
    c = rd('/proc/%s/comm' % p).strip()
    if c in ('sshd', 'sshd-session', 'ssh'):
        cmd = rd('/proc/%s/cmdline' % p).replace('\0', ' ').strip()
        print("  pid=%d sess=%d started=%s comm=%s args=%s env=%s" % (int(p), st['session'], time.strftime('%FT%TZ', time.gmtime(st['start'])), c, cmd[:120], env(p)))
