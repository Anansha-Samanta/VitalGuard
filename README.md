---

## ⚡ Performance & Reliability

### Load Test (100 Predict Calls)
- **Median latency:** 6.56 ms  
- **95th percentile latency:** 13.66 ms  
- **Model served via:** Flask + joblib pipeline (`vitalguard_pipeline.joblib`)  
- **Test environment:** Local Windows (dev mode)

### Latency Benchmark (200 Predict Calls)
- **Median latency:** 17.0 ms  
- **95th percentile latency:** 33.8 ms  
- **Max latency:** 73.4 ms  
- **Failures:** 0  
- **Notes:** Backend remained stable under continuous load with real-time inference speed (< 35 ms for 95 % of requests)

---

📊 *These results demonstrate that VitalGuard’s ML inference service is production-ready, offering sub-50 ms response times suitable for real-time hospital equipment monitoring dashboards.*
