# latency_benchmark.py
"""
Latency benchmark and demo helper for VitalGuard backend.

- Runs warmup requests (not measured) then N measured POSTs to /predict
- Optionally exercises /explain and /simulate_fix
- Fetches /metrics and /health and saves snapshots under docs/
- Writes latency_results.json (raw) and docs/latency_summary.md (human readable)

Usage:
  python latency_benchmark.py [N] [--explain] [--simulate]
Examples:
  python latency_benchmark.py
  python latency_benchmark.py 500 --explain
"""

import requests, time, json, sys, statistics, math
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).parent.resolve()
API_BASE = "http://127.0.0.1:5000"
PREDICT_ENDPOINT = f"{API_BASE}/predict"
EXPLAIN_ENDPOINT = f"{API_BASE}/explain"
SIMULATE_ENDPOINT = f"{API_BASE}/simulate_fix"
METRICS_ENDPOINT = f"{API_BASE}/metrics"
HEALTH_ENDPOINT = f"{API_BASE}/health"

OUT_RAW = ROOT / "latency_results.json"
DOCS = ROOT / "docs"
DOCS.mkdir(parents=True, exist_ok=True)
OUT_LATENCY_DOC = DOCS / "latency_summary.md"
OUT_METRICS_JSON = DOCS / "metrics_api_snapshot.json"
OUT_HEALTH_JSON = DOCS / "health_api_snapshot.json"

# Config
DEFAULT_N = 200
WARMUP = 10

payload = {
    "voltage": 220,
    "current": 2.1,
    "temperature": 65,
    "vibration": 0.5,
    "uptime_hours": 150,
    "error_count_last_24h": 1
}

explain_payload = {
    "telemetry": payload,
    "prediction": {"prob": 0.0, "risk": "Low"}
}

def do_request(session, url, json_payload):
    start = time.time()
    r = session.post(url, json=json_payload, timeout=10)
    elapsed_ms = (time.time() - start) * 1000.0
    try:
        body = r.json()
        ok = True
    except Exception:
        body = {"status_code": r.status_code, "text": r.text[:200]}
        ok = False
    return elapsed_ms, ok, body

def percentile95(arr):
    if not arr:
        return None
    arr_sorted = sorted(arr)
    # Use 1-based rank: position = ceil(0.95 * n)
    n = len(arr_sorted)
    rank = math.ceil(0.95 * n)
    idx = max(0, min(n - 1, rank - 1))
    return arr_sorted[idx]

def run(n=DEFAULT_N, do_explain=False, do_simulate=False):
    s = requests.Session()
    print(f"[{datetime.utcnow().isoformat()}] Warmup {WARMUP} requests (not measured)...")
    for _ in range(WARMUP):
        try:
            do_request(s, PREDICT_ENDPOINT, payload)
        except Exception:
            time.sleep(0.01)

    times = []
    failures = 0
    raws = []
    print(f"[{datetime.utcnow().isoformat()}] Running {n} measured requests to {PREDICT_ENDPOINT}...")
    for i in range(n):
        try:
            t, ok, body = do_request(s, PREDICT_ENDPOINT, payload)
            times.append(t)
            raws.append({"i": i, "latency_ms": t, "ok": ok, "body": body})
            if not ok:
                failures += 1
        except Exception as e:
            raws.append({"i": i, "error": str(e)})
            failures += 1

    stats = {
        "count": len(times),
        "median_ms": statistics.median(times) if times else None,
        "p95_ms": percentile95(times),
        "min_ms": min(times) if times else None,
        "max_ms": max(times) if times else None,
        "stdev_ms": statistics.stdev(times) if len(times) > 1 else 0.0,
        "failures": failures
    }

    out = {
        "timestamp_utc": datetime.utcnow().isoformat(),
        "stats": stats,
        "raw": raws,
        "payload": payload
    }

    # Write raw results
    OUT_RAW.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[{datetime.utcnow().isoformat()}] Done. Results written to {OUT_RAW}")

    # Optionally call explain & simulate once to exercise endpoints and metrics
    explain_resp = None
    simulate_resp = None
    if do_explain:
        try:
            print("Calling /explain for a sample prediction...")
            r = s.post(EXPLAIN_ENDPOINT, json=explain_payload, timeout=10)
            explain_resp = r.json() if r.ok else {"status_code": r.status_code, "text": r.text[:200]}
        except Exception as e:
            explain_resp = {"error": str(e)}
    if do_simulate:
        try:
            print("Calling /simulate_fix (simulation only)...")
            r = s.post(SIMULATE_ENDPOINT, json={}, timeout=10)
            simulate_resp = r.json() if r.ok else {"status_code": r.status_code, "text": r.text[:200]}
        except Exception as e:
            simulate_resp = {"error": str(e)}

    # Fetch /metrics and /health snapshots for docs
    metrics_snapshot = None
    health_snapshot = None
    try:
        metrics_snapshot = s.get(METRICS_ENDPOINT, timeout=5).json()
        OUT_METRICS_JSON.write_text(json.dumps(metrics_snapshot, indent=2), encoding="utf-8")
    except Exception as e:
        metrics_snapshot = {"error": str(e)}
    try:
        health_snapshot = s.get(HEALTH_ENDPOINT, timeout=5).json()
        OUT_HEALTH_JSON.write_text(json.dumps(health_snapshot, indent=2), encoding="utf-8")
    except Exception as e:
        health_snapshot = {"error": str(e)}

    # Write human-friendly summary
    summary_lines = [
        f"# VitalGuard Latency Benchmark — {datetime.utcnow().isoformat()} (UTC)",
        "",
        f"- Requests measured: {stats['count']}",
        f"- Failures: {stats['failures']}",
        f"- Median latency (ms): {stats['median_ms']}",
        f"- P95 latency (ms): {stats['p95_ms']}",
        f"- Min latency (ms): {stats['min_ms']}",
        f"- Max latency (ms): {stats['max_ms']}",
        f"- Stddev (ms): {stats['stdev_ms']}",
        "",
        "## Sample explain response (if requested)",
        json.dumps(explain_resp, indent=2) if explain_resp is not None else "Not requested",
        "",
        "## Sample simulate response (if requested)",
        json.dumps(simulate_resp, indent=2) if simulate_resp is not None else "Not requested",
        "",
        "## /metrics snapshot",
        json.dumps(metrics_snapshot, indent=2),
        "",
        "## /health snapshot",
        json.dumps(health_snapshot, indent=2),
        ""
    ]
    OUT_LATENCY_DOC.write_text("\n".join(summary_lines), encoding="utf-8")
    print(f"Wrote summary to {OUT_LATENCY_DOC}")

    # return stats for immediate printing
    return stats

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else DEFAULT_N
    do_explain = "--explain" in sys.argv
    do_simulate = "--simulate" in sys.argv
    stats = run(n=n, do_explain=do_explain, do_simulate=do_simulate)
    print(json.dumps(stats, indent=2))
