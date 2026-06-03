import api from "./courseApi";

export const getGeneratedManifest = async () => {
  const response = await api.get("/generated/manifest");
  return response.data;
};

export const getGeneratedNode = async (nodeId) => {
  const response = await api.get(`/generated/node/${nodeId}`);
  return response.data;
};