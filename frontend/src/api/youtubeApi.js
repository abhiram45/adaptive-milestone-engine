import api from "./courseApi";

export const getYouTubeManifest = async () => {
  const response = await api.get("/youtube/manifest");
  return response.data;
};

export const getYouTubeNode = async (nodeId) => {
  const response = await api.get(`/youtube/node/${nodeId}`);
  return response.data;
};