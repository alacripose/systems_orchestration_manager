import json
import os

s = os.statvfs("/mnt/f")
free = s.f_bavail * s.f_frsize
total = s.f_blocks * s.f_frsize
print(json.dumps({
    "path": "/mnt/f",
    "free_bytes": free,
    "free_gib": round(free / (1024 ** 3), 3),
    "total_bytes": total,
    "total_gib": round(total / (1024 ** 3), 3),
    "used_bytes": total - free,
}))
