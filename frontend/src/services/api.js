import axios from "axios";

const base = import.meta.env.VITE_API_BASE_URL;

export const generatePlan = (data) =>
  axios.post(`${base}/plan/generate`, data);

export const fetchResearch = (goal) =>
  axios.get(`${base}/plan/research`, { params: { goal } });

export const sendChat = (session_id, message) =>
  axios.post(`${base}/plan/chat`, { session_id, message });