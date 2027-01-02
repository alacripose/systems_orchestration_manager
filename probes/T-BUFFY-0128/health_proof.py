import json, ssl, time, urllib.request, datetime

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
url = "https://127.0.0.1:8443/health"
print("start", datetime.datetime.utcnow().strftime("%FT%TZ"))
for i in range(1, 15):
    t0 = time.time()
    try:
        with urllib.request.urlopen(url, timeout=20, context=ctx) as r:
            raw = r.read().decode("utf-8", "replace")
            dt = round(time.time() - t0, 3)
            print("try", i, "http", r.status, "sec", dt)
            try:
                j = json.loads(raw)
                st = j.get("store")
                print("store:", json.dumps(st)[:600])
                print("top keys:", sorted(j.keys())[:30])
                print("pid-ish:", {k: j.get(k) for k in ("pid", "started", "started_at", "version", "boot", "contract_sha256") if k in j})
            except Exception as e:
                print("body head:", raw[:500], "parse err", e)
            break
    except Exception as e:
        print("try", i, "ERR", str(e)[:120], "sec", round(time.time() - t0, 3))
        time.sleep(5)
print("end", datetime.datetime.utcnow().strftime("%FT%TZ"))
