import json, platform, subprocess
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return (r.stdout.strip() or r.stderr.strip())
osrel = [x for x in open('/etc/os-release').read().splitlines() if x.startswith('PRETTY_NAME=')]
node = run(['/usr/local/bin/node', '--version']) if __import__('os').path.exists('/usr/local/bin/node') else run(['node', '--version'])
print(json.dumps({
    'os_release': osrel,
    'python': platform.python_version(),
    'node_version': node,
    'kernel': platform.release()
}, sort_keys=True))
