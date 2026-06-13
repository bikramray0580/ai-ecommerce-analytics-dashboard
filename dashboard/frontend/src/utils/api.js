import axios from "axios";
const api = axios.create({ baseURL: "/api" });
export const getSummary       = ()       => api.get("/summary");
export const getRevenueTime   = (hours)  => api.get(`/revenue-over-time?hours=${hours}`);
export const getTopProducts   = ()       => api.get("/top-products");
export const getCategoryBreak = ()       => api.get("/category-breakdown");
export const getCityStats     = ()       => api.get("/city-stats");
export const getRecentEvents  = ()       => api.get("/recent-events");
export const getFunnel        = ()       => api.get("/funnel");
