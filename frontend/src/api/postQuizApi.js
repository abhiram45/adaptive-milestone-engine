import api from "./courseApi";

export const getPostQuiz = async () => {
  const response = await api.get("/quiz/post");
  return response.data;
};

export const submitPostQuiz = async (answers) => {
  const response = await api.post("/quiz/post/submit", { answers });
  return response.data;
};