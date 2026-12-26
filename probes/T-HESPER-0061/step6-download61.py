import hashlib, json, os, shutil, urllib.request, zipfile

lane = '/mnt/f/Documents/systems_orchestration_manager/probes/T-HESPER-0061'
url = 'https://github.com/GBMilady/kiroku/releases/download/v1.4.12/kiroku-v1.4.12-x86_64-pc-windows-msvc.zip'
expected_zip_sha = 'a4eea70276dd01f67ad5a4cb80c001e0db3d54da44232480f1677075aa3335a7'
expected_exe_sha = 'c5a10113d1860e83319e1d842350fdc49460d7f89214773e3efac173bee0cda8'
dist = os.path.join(lane, 'dist')
build = os.path.join(lane, 'build')
os.makedirs(dist, exist_ok=True)
os.makedirs(build, exist_ok=True)
zip_path = os.path.join(dist, 'kiroku-v1.4.12-x86_64-pc-windows-msvc.zip')
exe_path = os.path.join(build, 'kiroku.exe')
result = {'url': url, 'archive_path': zip_path}
try:
    with urllib.request.urlopen(url, timeout=120) as r, open(zip_path, 'wb') as f:
        while True:
            b = r.read(1024 * 1024)
            if not b:
                break
            f.write(b)
    data = open(zip_path, 'rb').read()
    result['archive_bytes'] = len(data)
    result['archive_sha256'] = hashlib.sha256(data).hexdigest()
    result['archive_sha256_ok'] = result['archive_sha256'] == expected_zip_sha
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        result['archive_entries'] = names
        exe_members = [n for n in names if n.replace('\\', '/').lower().endswith('/kiroku.exe') or n.lower() == 'kiroku.exe']
        if len(exe_members) != 1:
            raise RuntimeError('expected one kiroku.exe member, got ' + repr(exe_members))
        with z.open(exe_members[0]) as src, open(exe_path, 'wb') as dst:
            shutil.copyfileobj(src, dst)
        result['exe_member'] = exe_members[0]
    exe_data = open(exe_path, 'rb').read()
    result['exe_path'] = exe_path
    result['exe_bytes'] = len(exe_data)
    result['exe_sha256'] = hashlib.sha256(exe_data).hexdigest()
    result['exe_sha256_ok'] = result['exe_sha256'] == expected_exe_sha
    result['exe_sha256_expected'] = expected_exe_sha
finally:
    if os.path.exists(zip_path):
        os.remove(zip_path)
    if os.path.isdir(dist) and not os.listdir(dist):
        os.rmdir(dist)
result['archive_removed'] = not os.path.exists(zip_path)
result['dist_exists'] = os.path.exists(dist)
result['ok'] = bool(result.get('archive_sha256_ok') and result.get('exe_sha256_ok') and result.get('archive_removed'))
print(json.dumps(result, indent=2))
if not result['ok']:
    raise SystemExit(1)
