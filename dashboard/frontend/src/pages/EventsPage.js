import React, { useEffect, useState, useRef } from "react";
import { getRecentEvents } from "../utils/api";

export default function EventsPage() {
  const [events, setEvents] = useState([]);
  const [auto,   setAuto]   = useState(true);
  const timerRef = useRef(null);

  const load = () => getRecentEvents().then(r => setEvents(r.data)).catch(()=>{});

  useEffect(() => {
    load();
    if (auto) {
      timerRef.current = setInterval(load, 5000);
    }
    return () => clearInterval(timerRef.current);
  }, [auto]);

  const fmt = (ts) => {
    try { return new Date(ts).toLocaleTimeString(); }
    catch { return ts; }
  };

  return (
    <div>
      <div style={{display:"flex",justifyContent:"space-between",alignItems:"center",marginBottom:24}}>
        <h1 style={{margin:0}}>Live event stream</h1>
        <label style={{display:"flex",alignItems:"center",gap:8,color:"var(--muted)",fontSize:13,cursor:"pointer"}}>
          <input type="checkbox" checked={auto} onChange={e=>setAuto(e.target.checked)}/>
          Auto-refresh (5s)
        </label>
      </div>

      <div className="card" style={{padding:0,overflow:"hidden"}}>
        <table>
          <thead>
            <tr>
              <th>Time</th><th>Event</th><th>Product</th>
              <th>Category</th><th>Amount</th><th>City</th>
            </tr>
          </thead>
          <tbody>
            {events.map((e, i) => (
              <tr key={i} style={{opacity: i < 5 ? 1 : 0.7}}>
                <td style={{color:"var(--muted)",fontFamily:"JetBrains Mono,monospace",fontSize:12}}>{fmt(e.timestamp)}</td>
                <td><span className={`badge ${e.event_type}`}>{e.event_type}</span></td>
                <td>{e.product_name}</td>
                <td style={{color:"var(--muted)"}}>{e.category}</td>
                <td style={{fontFamily:"JetBrains Mono,monospace",color: e.event_type==="purchase" ? "var(--green)" : "var(--muted)"}}>
                  {e.event_type === "purchase" ? `₹${e.total_amount}` : "—"}
                </td>
                <td style={{color:"var(--muted)"}}>{e.city}</td>
              </tr>
            ))}
            {events.length === 0 && (
              <tr><td colSpan={6} style={{textAlign:"center",color:"var(--muted)",padding:32}}>
                No events yet. Start the simulator.
              </td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
