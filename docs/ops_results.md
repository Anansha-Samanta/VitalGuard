## Load test (100 predict calls)
- Date: 2025-10-31
- Calls: 101 predict, 1 explain
- Median latency: 6.56 ms
- 95th percentile latency: 13.66 ms
- Notes: Local dev machine; backend served via Flask + joblib; model loaded as pipeline from vitalguard_pipeline.joblib
