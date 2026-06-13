import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { getTopProducts } from "../utils/api";

const COLORS = ["#22d3ee","#4ade80","#fbbf24","#f87171","#a78bfa","#fb923c","#34d399","#60a5fa"];

export default function ProductsPage() {
  const [products, setProducts] = useState([]);

  useEffect(() => {
    getTopProducts().then(r => setProducts(r.data)).catch(()=>{});
  }, []);

  const tip = { contentStyle: { background:"#111113", border:"1px solid #1e1e22", borderRadius:8, fontSize:12 } };

  return (
    <div>
      <h1>Product performance</h1>

      <div className="card" style={{marginBottom:20}}>
        <h2>Top products by revenue (24h)</h2>
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={products}>
            <XAxis dataKey="product_name" tick={{fill:"#52525b",fontSize:11}} interval={0} angle={-20} textAnchor="end" height={60}/>
            <YAxis tick={{fill:"#52525b",fontSize:11}} tickFormatter={v=>`₹${v}`}/>
            <Tooltip {...tip} formatter={v=>[`₹${v}`,"Revenue"]}/>
            <Bar dataKey="revenue" radius={[6,6,0,0]}>
              {products.map((_,i) => <Cell key={i} fill={COLORS[i % COLORS.length]}/>)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2>Product breakdown</h2>
        <table>
          <thead>
            <tr><th>#</th><th>Product</th><th>Category</th><th>Units sold</th><th>Revenue</th></tr>
          </thead>
          <tbody>
            {products.map((p, i) => (
              <tr key={p.product_name}>
                <td style={{color:"var(--muted)"}}>{i+1}</td>
                <td>{p.product_name}</td>
                <td><span className="badge add_to_cart">{p.category}</span></td>
                <td>{p.units_sold}</td>
                <td style={{color:"var(--green)",fontFamily:"JetBrains Mono,monospace"}}>₹{p.revenue?.toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
