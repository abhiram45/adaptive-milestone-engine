import api from "./courseApi";

export const getInitialQuiz = async () => {
  const response = await api.get("/quiz/initial");
  return response.data;
};

export const submitInitialQuiz = async (answers) => {
  const response = await api.post("/quiz/initial/submit", { answers });
  return response.data;
};