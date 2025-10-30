const API_ROOT = "http://localhost:5000";

export async function predictTelemetry(payload){
  const res = await fetch(`${API_ROOT}/predict`, {
    method: "POST",
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function explainPrediction(payload){
  const res = await fetch(`${API_ROOT}/explain`, {
    method: "POST",
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify(payload)
  });
  return res.json();
}
