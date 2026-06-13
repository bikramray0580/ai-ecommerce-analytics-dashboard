import React, { useState, useEffect } from "react";
import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import OverviewPage  from "./pages/OverviewPage";
import ProductsPage  from "./pages/ProductsPage";
import FunnelPage    from "./pages/FunnelPage";
import EventsPage    from "./pages/EventsPage";
import "./App.css";

function App() {
  const [pulse, setPulse] = useState(false);
  useEffect(() => {
    const id = setInterval(() => setPulse(p => !p), 2000);
    return () => clearInterval(id);
  }, []);

  return (
    <BrowserRouter>
      <div className="app">
        <nav className="sidebar">
          <div className="logo">
            <span className={`dot ${pulse ? "on" : ""}`}/>
            ecom pipeline
          </div>
          <NavLink to="/"        end>Overview</NavLink>
          <NavLink to="/products">Products</NavLink>
          <NavLink to="/funnel">  Funnel</NavLink>
          <NavLink to="/events">  Live Events</NavLink>
        </nav>
        <main className="content">
          <Routes>
            <Route path="/"         element={<OverviewPage />} />
            <Route path="/products" element={<ProductsPage />} />
            <Route path="/funnel"   element={<FunnelPage />} />
            <Route path="/events"   element={<EventsPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
export default App;
