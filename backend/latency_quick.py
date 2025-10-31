# latency_quick.py
# Run a small latency check (10 requests) against /predict
import requests, time, json, statistics
URL = "http://127.0.0.1:5000/predict"
N = 10
payload = {"voltage":220,"current":2.1,"temperature":65,"vibration":0.4,"uptime_hours":150,"error_count_last_24h":1}
lat = []
sess = requests.Session()
for i in range(N):
    try:
        t0 = time.time()
        r = sess.post(URL, json=payload, timeout=5)
        dt = (time.time()-t0)*1000.0
        lat.append(dt)
        print(f"{i+1}/{N}: {dt:.1f} ms (status {r.status_code})")
    except Exception as e:
        print(f"{i+1}/{N}: ERROR {e}")
result = {
    "count": len(lat),
    "median_ms": statistics.median(lat) if lat else None,
    "p95_ms": (sorted(lat)[int(0.95*len(lat))-1] if lat else None),
    "raw": lat
}
with open("latency_quick_results.json","w") as f:
    json.dump(result, f, indent=2)
print("Saved latency_quick_results.json")
