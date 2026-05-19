import { api } from "./api";

export async function listEmployees() {
  const response = await api.get("/employees");
  return response.data;
}

export async function createEmployee(payload) {
  const response = await api.post("/employees", payload);
  return response.data;
}

export async function updateEmployee(id, payload) {
  const response = await api.put(`/employees/${id}`, payload);
  return response.data;
}

export async function deleteEmployee(id) {
  await api.delete(`/employees/${id}`);
}
