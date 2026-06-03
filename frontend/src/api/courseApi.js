import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

export const startCourse = async (topic) => {
  const response = await api.post("/course/start", { topic });
  return response.data;
};

export const setMilestone = async (target_level) => {
  const response = await api.post("/course/milestone", { target_level });
  return response.data;
};

export default api;