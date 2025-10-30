import React, { useState } from "react";
import { useParams } from "react-router-dom";
import { predictTelemetry, explainPrediction } from "../services/api";

export default function DeviceDetail(){
  const { id } = useParams();
  const [telemetry, setTelemetry] = useState({voltage:230,current:2,temperature:70,vibration:0.5,uptime_hours:120,error_count_last_24h:1});
  const [prediction, setPrediction] = useState(null);
  const [explain, setExplain] = useState(null);

  async function runPredict(){
    const res = await predictTelemetry(telemetry);
    setPrediction(res);
  }
  async function runExplain(){
    if(!prediction) return;
    const res = await explainPrediction({telemetry, prediction});
    setExplain(res.explanation);
  }

  return (
    <div style={{padding:20}}>
      <h2>Device: {id}</h2>
      <pre>{JSON.stringify(telemetry,null,2)}</pre>
      <button onClick={runPredict}>Run Predict</button>
      {prediction && <div>
        <h3>Prediction</h3>
        <pre>{JSON.stringify(prediction, null, 2)}</pre>
        <button onClick={runExplain}>Explain</button>
      </div>}
      {explain && <div>
        <h3>LLM Explanation</h3>
        <p>{explain}</p>
      </div>}
    </div>
  )
}
