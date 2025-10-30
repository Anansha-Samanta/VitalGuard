Purpose

Defines the exact feature names, types, expected units/ranges and a short example payload so the frontend and any integrator send the correct JSON to the backend /predict endpoint.

Feature contract (exact keys)

voltage — numeric. Unit: volts (V). Typical range: 0–240. Example: 230.

current — numeric. Unit: amperes (A). Typical range: 0–50. Example: 2.

temperature — numeric. Unit: degrees Celsius (°C). Typical range: -40–200 (device-specific). Example: 70.

vibration — numeric. Unit: g or mm/s depending on sensor (use consistent unit). Typical range: 0.0–10.0. Example: 0.6.

uptime_hours — numeric. Unit: hours since last restart. Typical range: 0–100000. Example: 120.

error_count_last_24h — numeric (integer). Count of recorded errors in the last 24 hours. Typical range: 0–100. Example: 1.

Notes & validation rules

All features are required. If a value is unknown, send 0 (but prefer accurate values).

Feature keys are case-sensitive. Use the exact lower-case names above.

The backend expects JSON object mapping feature keys to numbers (integers or floats).

Do not send additional nested structures; the top-level payload must be flat (the backend validates exact keys).

Example JSON payload
{
"voltage": 230,
"current": 2,
"temperature": 70,
"vibration": 0.6,
"uptime_hours": 120,
"error_count_last_24h": 1
}