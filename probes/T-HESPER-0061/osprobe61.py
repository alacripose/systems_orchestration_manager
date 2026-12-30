import datetime, hashlib, json, os, shutil
DATA = '/mnt/f/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-test'
out = {'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
u = shutil.disk_usage('/mnt/f')
out['free_bytes'] = u.free
out['free_gib'] = round(u.free / (1024 ** 3), 3)
files = []
if os.path.isdir(DATA):
    for root, dirs, names in os.walk(DATA):
        for n in sorted(names):
            p = os.path.join(root, n)
            try:
                data = open(p, 'rb').read()
                files.append({'rel': os.path.relpath(p, DATA).replace('\\', '/'), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'mtime': os.stat(p).st_mtime})
            except Exception as e:
                files.append({'rel': os.path.relpath(p, DATA).replace('\\', '/'), 'error': str(e)})
files.sort(key=lambda x: x['rel'])
out['data_files'] = files
out['data_file_count'] = len(files)
out['data_total_bytes'] = sum(f.get('bytes', 0) for f in files)
print(json.dumps(out, indent=2))
