import json, shutil, datetime
u = shutil.disk_usage('/mnt/f')
print(json.dumps({
  'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'mount': '/mnt/f',
  'total_bytes': u.total,
  'used_bytes': u.used,
  'free_bytes': u.free,
  'free_gib': round(u.free / (1024**3), 3),
}, sort_keys=True))
