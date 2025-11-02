# backend/metrics_persist.py
import json
import time
from pathlib import Path
from typing import Any, Dict

# File to persist metrics snapshots (keeps last N snapshots)
METRICS_FILE: Path = Path(__file__).parent / "metrics_history.json"
MAX_SNAPSHOTS = 100

def persist_snapshot(metrics_dict: Dict[str, Any]):
    """
    Append a timestamped snapshot of metrics to METRICS_FILE.
    Keeps only the last MAX_SNAPSHOTS items to avoid unbounded growth.

    This function is defensive: it will try not to crash the main app.
    """
    try:
        snapshot = {"ts": int(time.time()), "metrics": metrics_dict}
        if not METRICS_FILE.exists():
            # write first snapshot as a list
            with open(METRICS_FILE, "w", encoding="utf-8") as f:
                json.dump([snapshot], f, ensure_ascii=False, indent=2)
            return True

        # read, append, trim, write back
        with open(METRICS_FILE, "r+", encoding="utf-8") as f:
            try:
                arr = json.load(f)
                if not isinstance(arr, list):
                    arr = []
            except Exception:
                arr = []
            arr.append(snapshot)
            # keep only last MAX_SNAPSHOTS
            arr = arr[-MAX_SNAPSHOTS:]
            f.seek(0)
            json.dump(arr, f, ensure_ascii=False, indent=2)
            f.truncate()
        return True
    except Exception as e:
        # Log to stdout/stderr — do not raise in production request path
        print("Error persisting metrics:", e)
        return False
