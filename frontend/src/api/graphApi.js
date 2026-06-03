import api from "./courseApi";

export const getLearningPath = async (generate = false) => {
  const response = await api.get(`/graph/learning-path?generate=${generate}`);
  return response.data;
};