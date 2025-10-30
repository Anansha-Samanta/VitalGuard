import React from "react";
import { Link } from "react-router-dom";

const sampleDevices = [
  {id: "vent-01", name:"Ventilator #1", risk:"High"},
  {id: "pump-02", name:"Infusion Pump #2", risk:"Low"}
];

export default function Devices(){
  return (
    <div style={{padding:20}}>
      <h2>Devices</h2>
      <ul>
        {sampleDevices.map(d => (
          <li key={d.id}>
            <Link to={`/devices/${d.id}`}>{d.name}</Link> — <strong>{d.risk}</strong>
          </li>
        ))}
      </ul>
    </div>
  )
}
