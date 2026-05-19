import { api } from "./api";

export async function listPayrollInputs() {
  const response = await api.get("/payroll-inputs");
  return response.data;
}

export async function createPayrollInput(payload) {
  const response = await api.post("/payroll-inputs", payload);
  return response.data;
}

export async function updatePayrollInput(id, payload) {
  const response = await api.put(`/payroll-inputs/${id}`, payload);
  return response.data;
}

export async function deletePayrollInput(id) {
  await api.delete(`/payroll-inputs/${id}`);
}
