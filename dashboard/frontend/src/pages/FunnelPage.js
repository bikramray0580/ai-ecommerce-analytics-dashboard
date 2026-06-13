import React, { useEffect, useState } from "react";
import { FunnelChart, Funnel, LabelList, Tooltip, ResponsiveContainer } from "recharts";
import { getFunnel } from "../utils/api";

export default function FunnelPage() {
  const [data, setData] = useState([]);

  useEffect(() => {
    getFunnel().then(r => {
      const d = r.data;
      setData([
        { name: "Page views",       value: d.page_views,    fill: "#22d3ee" },
        { name: "Add to cart",      value: d.add_to_cart,   fill: "#4ade80" },
        { name: "Purchases",        value: d.purchases,     fill: "#fbbf24" },
        { name: "Payment failed",   value: d.payment_failed,fill: "#f87171" },
      ]);
    }).catch(()=>{});
  }, []);

  const conv = (a, b) => a && b ? ((b/a)*100).toFixed(1) + "%" : "—";

  return (
    <div>
      <h1>Conversion funnel (24h)</h1>

      <div className="grid-2">
        <div className="card">
          <h2>Funnel stages</h2>
          <ResponsiveContainer width="100%" height={300}>
            <FunnelChart>
              <Tooltip contentStyle={{ background:"#111113", border:"1px solid #1e1e22", borderRadius:8, fontSize:12 }}/>
              <Funnel dataKey="value" data={data} isAnimationActive>
                <LabelList position="right" fill="#e4e4e7" stroke="none" dataKey="name" style={{fontSize:13}}/>
              </Funnel>
            </FunnelChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h2>Conversion rates</h2>
          <table>
            <thead><tr><th>Stage</th><th>Count</th><th>Rate</th></tr></thead>
            <tbody>
              {data.map((d, i) => (
                <tr key={d.name}>
                  <td style={{color:d.fill}}>{d.name}</td>
                  <td style={{fontFamily:"JetBrains Mono,monospace"}}>{d.value?.toLocaleString()}</td>
                  <td style={{color:"var(--muted)"}}>
                    {i === 0 ? "baseline" : conv(data[i-1]?.value, d.value)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <div style={{marginTop:24,padding:16,background:"var(--bg)",borderRadius:8,border:"1px solid var(--border)"}}>
            <div style={{color:"var(--muted)",fontSize:12,marginBottom:6}}>Overall conversion</div>
            <div style={{fontFamily:"JetBrains Mono,monospace",fontSize:28,color:"var(--yellow)"}}>
              {conv(data[0]?.value, data[2]?.value)}
            </div>
            <div style={{color:"var(--muted)",fontSize:12,marginTop:4}}>views → purchases</div>
          </div>
        </div>
      </div>
    </div>
  );
}
