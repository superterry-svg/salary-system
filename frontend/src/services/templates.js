import { api } from "./api";

export async function listTemplates() {
  const response = await api.get("/salary-templates");
  return response.data;
}

export async function createTemplate(payload) {
  const response = await api.post("/salary-templates", payload);
  return response.data;
}

export async function updateTemplate(id, payload) {
  const response = await api.put(`/salary-templates/${id}`, payload);
  return response.data;
}

export async function deleteTemplate(id) {
  await api.delete(`/salary-templates/${id}`);
}
