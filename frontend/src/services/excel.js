import { api } from "./api";

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

export async function exportEmployees(employeeId = "") {
  const response = await api.get("/excel/employees/export", {
    params: employeeId ? { employee_id: employeeId } : {},
    responseType: "blob",
  });
  downloadBlob(response.data, employeeId ? `employee_${employeeId}.xlsx` : "employees.xlsx");
}

export async function exportPayrollMonth(payrollMonth) {
  const response = await api.get("/excel/payroll/export", {
    params: { payroll_month: payrollMonth },
    responseType: "blob",
  });
  downloadBlob(response.data, `payroll_${payrollMonth}.xlsx`);
}

export async function importPayrollExcel(file, confirm = false) {
  const content = await file.arrayBuffer();
  const response = await api.post("/excel/payroll/import", content, {
    params: { confirm },
    headers: {
      "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    },
  });
  return response.data;
}
