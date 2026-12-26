import hashlib, json, os, datetime
root = '/mnt/f/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-live'
files = []
dirs = []
total = 0
if os.path.isdir(root):
    for dp, dn, fn in os.walk(root):
        dn.sort()
        fn.sort()
        rel_d = os.path.relpath(dp, root)
        if rel_d != '.':
            dirs.append(rel_d)
        for name in fn:
            p = os.path.join(dp, name)
            rel = os.path.relpath(p, root)
            st = os.stat(p)
            total += st.st_size
            entry = {'rel': rel, 'bytes': st.st_size, 'sha256': None, 'readable': True, 'read_error': None}
            try:
                data = open(p, 'rb').read()
                entry['bytes'] = len(data)
                entry['sha256'] = hashlib.sha256(data).hexdigest()
            except Exception as e:
                entry['readable'] = False
                entry['read_error'] = type(e).__name__ + ': ' + str(e)
            files.append(entry)
locks = [{'rel': f['rel'], 'bytes': f['bytes'], 'sha256': f['sha256'], 'readable': f['readable'], 'has_content': f['bytes'] > 0} for f in files if f['rel'].endswith('.lock') or '.lock' in os.path.basename(f['rel'])]
print(json.dumps({'root': root, 'exists': os.path.isdir(root), 'checked_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'file_count': len(files), 'total_bytes': total, 'dirs': dirs, 'files': files, 'lock_files': locks, 'lock_content_files': [x for x in locks if x['has_content']], 'unreadable_files': [x['rel'] for x in files if not x['readable']]}))
