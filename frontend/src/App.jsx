import { BrowserRouter as Router, Routes, Route, Link } from "react-router-dom";
import Home from "./pages/Home";
import Devices from "./pages/Devices";
import DeviceDetail from "./pages/DeviceDetail";

export default function App(){
  return (
    <Router>
      <nav style={{padding:10}}>
        <Link to="/">Home</Link> | <Link to="/devices">Devices</Link>
      </nav>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/devices" element={<Devices />} />
        <Route path="/devices/:id" element={<DeviceDetail />} />
      </Routes>
    </Router>
  )
}
