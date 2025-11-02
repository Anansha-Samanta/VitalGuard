# VitalGuard Latency Benchmark — 2025-11-02T06:12:50.744082 (UTC)

- Requests measured: 500
- Failures: 0
- Median latency (ms): 11.327505111694336
- P95 latency (ms): 31.6469669342041
- Min latency (ms): 0.0
- Max latency (ms): 768.1734561920166
- Stddev (ms): 36.04071628741479

## Sample explain response (if requested)
{
  "explanation": "[LLM MOCK] Device shows elevated temperature and vibration. Suggest inspect motor assembly, check cooling vents, record runtime logs, and escalate to human technician if critical.",
  "prompt_used": "You are a biomedical equipment maintenance assistant. Prioritize patient safety. Telemetry: {'voltage': 220, 'current': 2.1, 'temperature': 65, 'vibration': 0.5, 'uptime_hours': 150, 'error_count_last_24h': 1}. Prediction: {'prob': 0.0, 'risk': 'Low'}. Provide: 1) one-sentence summary, 2) safe next steps (non-invasive first), 3) technician checks, 4) logs to collect."
}

## Sample simulate response (if requested)
{
  "note": "Simulation only \u2014 no action executed.",
  "simulated_fix": "Check cooling fan, clean vents, schedule technician check; DO NOT power off critical devices via API."
}

## /metrics snapshot
{
  "explain_requests": 1,
  "latency_count": 512,
  "latency_median_ms": 2.617359161376953,
  "latency_p95_ms": 9.52911376953125,
  "predict_requests": 510,
  "requests_total": 512,
  "simulate_requests": 1
}

## /health snapshot
{
  "model_loaded": true,
  "model_path": "D:\\DUSTU\\SRM KTR 2023\\VitalGuard\\backend\\model\\vitalguard_pipeline.joblib",
  "model_type": "pipeline",
  "preprocessor_loaded": false,
  "scaler_loaded": false,
  "status": "ok"
}
