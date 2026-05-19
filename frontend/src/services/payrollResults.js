import { api } from "./api";

export async function calculatePayroll(payrollInputId) {
  const response = await api.post(`/payroll/calculate/${payrollInputId}`);
  return response.data;
}

export async function listPayrollResults() {
  const response = await api.get("/payroll/results");
  return response.data;
}
