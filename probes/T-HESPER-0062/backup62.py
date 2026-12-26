import hashlib, json, os
src = '/mnt/c/Users/ala/.gemini/config/mcp_config.json'
lane = '/mnt/f/Documents/systems_orchestration_manager/probes/T-HESPER-0062'
dst_dir = os.path.join(lane, 'backup')
os.makedirs(dst_dir, exist_ok=True)
dst = os.path.join(dst_dir, 'mcp_config.pre')
data = open(src, 'rb').read()
with open(dst, 'wb') as f:
    f.write(data)
print(json.dumps({'source': src, 'backup': dst, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'hex': data.hex()}))
