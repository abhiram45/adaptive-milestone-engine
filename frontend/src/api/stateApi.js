import api from "./courseApi";

export const getCourseState = async () => {
  const response = await api.get("/state");
  return response.data;
};

export const selectBranch = async (branch) => {
  const response = await api.post("/state/branch", { branch });
  return response.data;
};