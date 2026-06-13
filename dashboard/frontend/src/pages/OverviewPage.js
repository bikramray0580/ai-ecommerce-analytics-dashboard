import React, { useEffect, useState } from "react";
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer,
  BarChart, Bar, Cell,
} from "recharts";
import { getSummary, getRevenueTime, getCategoryBreak, getCityStats } from "../utils/api";

const COLORS = ["#22d3ee","#4ade80","#fbbf24","#f87171","#a78bfa","#fb923c"];

const fmt = (n) => n >= 1000 ? `₹${(n/1000).toFixed(1)}k` : `₹${n}`;

export default function OverviewPage() {
  const [summary,  setSummary]  = useState(null);
  const [revenue,  setRevenue]  = useState([]);
  const [cats,     setCats]     = useState([]);
  const [cities,   setCities]   = useState([]);
  const [hours,    setHours]    = useState(6);

  const load = () => {
    getSummary().then(r => setSummary(r.data)).catch(()=>{});
    getRevenueTime(hours).then(r => setRevenue(r.data.map(d => ({
      ...d, minute: new Date(d.minute).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"})
    })))).catch(()=>{});
    getCategoryBreak().then(r => setCats(r.data)).catch(()=>{});
    getCityStats().then(r => setCities(r.data)).catch(()=>{});
  };

  useEffect(() => { load(); const id = setInterval(load, 15000); return () => clearInterval(id); }, [hours]);

  const tip = { contentStyle: { background:"#111113", border:"1px solid #1e1e22", borderRadius:8, fontSize:12 } };

  return (
    <div>
      <h1>Pipeline overview</h1>

      {summary && (
        <div className="stat-grid">
          <div className="stat"><div className="label">Total events</div><div className="value">{summary.total_events?.toLocaleString()}</div></div>
          <div className="stat"><div className="label">Orders</div><div className="value green">{summary.total_orders?.toLocaleString()}</div></div>
          <div className="stat"><div className="label">Revenue (24h)</div><div className="value">{fmt(summary.total_revenue)}</div></div>
          <div className="stat"><div className="label">Unique users</div><div className="value">{summary.unique_users?.toLocaleString()}</div></div>
          <div className="stat"><div className="label">Failed payments</div><div className="value red">{summary.failed_payments}</div></div>
        </div>
      )}

      <div className="card">
        <div style={{display:"flex",justifyContent:"space-between",alignItems:"center",marginBottom:14}}>
          <h2>Revenue over time</h2>
          <select value={hours} onChange={e=>setHours(+e.target.value)}
            style={{background:"var(--bg)",border:"1px solid var(--border)",color:"var(--muted)",borderRadius:6,padding:"4px 8px",fontSize:12}}>
            <option value={1}>Last 1h</option>
            <option value={6}>Last 6h</option>
            <option value={24}>Last 24h</option>
          </select>
        </div>
        <ResponsiveContainer width="100%" height={200}>
          <AreaChart data={revenue}>
            <defs>
              <linearGradient id="rg" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%"  stopColor="#22d3ee" stopOpacity={0.2}/>
                <stop offset="95%" stopColor="#22d3ee" stopOpacity={0}/>
              </linearGradient>
            </defs>
            <XAxis dataKey="minute" tick={{fill:"#52525b",fontSize:11}} interval="preserveStartEnd"/>
            <YAxis tick={{fill:"#52525b",fontSize:11}} tickFormatter={v=>`₹${v}`}/>
            <Tooltip {...tip} formatter={v=>[`₹${v}`,"Revenue"]}/>
            <Area type="monotone" dataKey="revenue" stroke="#22d3ee" strokeWidth={2} fill="url(#rg)"/>
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="grid-2">
        <div className="card">
          <h2>Revenue by category</h2>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={cats} layout="vertical">
              <XAxis type="number" tick={{fill:"#52525b",fontSize:11}} tickFormatter={v=>`₹${v}`}/>
              <YAxis type="category" dataKey="category" tick={{fill:"#52525b",fontSize:11}} width={80}/>
              <Tooltip {...tip} formatter={v=>[`₹${v}`,"Revenue"]}/>
              <Bar dataKey="revenue" radius={[0,6,6,0]}>
                {cats.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]}/>)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h2>Top cities by revenue</h2>
          <table>
            <thead><tr><th>City</th><th>Orders</th><th>Revenue</th></tr></thead>
            <tbody>
              {cities.slice(0,7).map(c => (
                <tr key={c.city}>
                  <td>{c.city}</td>
                  <td>{c.orders}</td>
                  <td style={{color:"var(--green)"}}>₹{c.revenue?.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
