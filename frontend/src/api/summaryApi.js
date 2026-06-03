import api from "./courseApi";

export const getCourseSummary = async () => {
  const response = await api.get("/course/summary");
  return response.data;
};