import json, shutil
u = shutil.disk_usage('/mnt/f')
print(json.dumps({'path': '/mnt/f', 'total_bytes': u.total, 'free_bytes': u.free, 'used_bytes': u.used}))
