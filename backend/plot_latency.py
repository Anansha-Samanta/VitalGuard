# backend/plot_latency.py
"""
Reads backend/latency_results.json and produces:
- backend/docs/latency_histogram.png (histogram with P95 vertical line)
- backend/docs/latency_stats.json (summary)
"""
import json
from pathlib import Path
import math
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
IN_FILE = ROOT / "latency_results.json"
DOCS = ROOT / "docs"
DOCS.mkdir(parents=True, exist_ok=True)
OUT_PNG = DOCS / "latency_histogram.png"
OUT_STATS = DOCS / "latency_stats.json"

if not IN_FILE.exists():
    raise SystemExit(f"Missing file: {IN_FILE}. Run latency_benchmark.py first.")

data = json.loads(IN_FILE.read_text(encoding="utf-8"))
times = [r["latency_ms"] for r in data.get("raw", []) if "latency_ms" in r]

if not times:
    raise SystemExit("No latency data found in latency_results.json")

# compute stats
times_sorted = sorted(times)
n = len(times)
median = times_sorted[n//2]
p95_idx = max(0, math.ceil(0.95*n)-1)
p95 = times_sorted[p95_idx]
_min = min(times_sorted)
_max = max(times_sorted)

stats = {
    "count": n,
    "median_ms": median,
    "p95_ms": p95,
    "min_ms": _min,
    "max_ms": _max
}
OUT_STATS.write_text(json.dumps(stats, indent=2))

# plot histogram
plt.figure(figsize=(8,4))
plt.hist(times, bins=40)
plt.axvline(p95, linestyle='--', linewidth=1.5)
plt.title("Latency distribution (ms) — VitalGuard predict endpoint")
plt.xlabel("Latency (ms)")
plt.ylabel("Count")
# annotate p95
plt.text(p95, plt.ylim()[1]*0.9, f"P95 = {p95:.2f} ms", rotation=90, va='top')
plt.tight_layout()
plt.savefig(OUT_PNG, dpi=150)
print("Wrote", OUT_PNG)
print("Wrote", OUT_STATS)
