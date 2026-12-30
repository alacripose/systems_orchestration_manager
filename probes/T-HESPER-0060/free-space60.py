import shutil
import json
import datetime
u = shutil.disk_usage('/mnt/f')
print(json.dumps({
    "free_bytes": u.free,
    "free_gib": round(u.free / (1024 ** 3), 3),
    "mount": "/mnt/f",
    "time_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "total_bytes": u.total,
    "used_bytes": u.used,
}))
