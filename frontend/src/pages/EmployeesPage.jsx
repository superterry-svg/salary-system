import { useCallback, useState } from "react";
import PageHeader from "../components/PageHeader";
import StatusMessage from "../components/StatusMessage";
import { useApiList } from "../hooks/useApiList";
import { createEmployee, deleteEmployee, listEmployees, updateEmployee } from "../services/employees";
import { listTemplates } from "../services/templates";
import { getErrorMessage } from "../services/api";
import { exportEmployees } from "../services/excel";

const emptyForm = {
  id: "",
  chinese_name: "",
  english_name: "",
  job_type: "",
  base_salary: 0,
  template_id: "",
  custom_formula: "",
  rate_type: "",
  hire_date: "",
  status: "Active",
  note: "",
};

export default function EmployeesPage() {
  const fetchEmployees = useCallback(() => listEmployees(), []);
  const fetchTemplates = useCallback(() => listTemplates(), []);
  const employees = useApiList(fetchEmployees);
  const templates = useApiList(fetchTemplates);
  const [form, setForm] = useState(emptyForm);
  const [saving, setSaving] = useState(false);
  const [exporting, setExporting] = useState(false);

  function updateField(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    employees.setError("");
    try {
      await createEmployee({
        ...form,
        base_salary: Number(form.base_salary || 0),
        template_id: form.template_id || null,
      });
      setForm(emptyForm);
      await employees.reload();
    } catch (error) {
      employees.setError(getErrorMessage(error));
    } finally {
      setSaving(false);
    }
  }

  async function handleInlineUpdate(employee, field, value) {
    employees.setError("");
    try {
      await updateEmployee(employee.id, {
        [field]: field === "base_salary" ? Number(value || 0) : value,
      });
      await employees.reload();
    } catch (error) {
      employees.setError(getErrorMessage(error));
    }
  }

  async function handleDelete(id) {
    employees.setError("");
    try {
      await deleteEmployee(id);
      await employees.reload();
    } catch (error) {
      employees.setError(getErrorMessage(error));
    }
  }

  async function handleExport(employeeId = "") {
    setExporting(true);
    employees.setError("");
    try {
      await exportEmployees(employeeId);
    } catch (error) {
      employees.setError(getErrorMessage(error));
    } finally {
      setExporting(false);
    }
  }

  return (
    <section>
      <PageHeader
        title="員工列表"
        actions={<button className="btn" type="button" disabled={exporting} onClick={() => handleExport()}>匯出所有員工</button>}
      />
      <StatusMessage loading={employees.loading || templates.loading} error={employees.error || templates.error} />

      <form className="panel mb-5 grid gap-3 p-4 md:grid-cols-4" onSubmit={handleSubmit}>
        <input className="field" placeholder="員工ID" value={form.id} onChange={(e) => updateField("id", e.target.value)} required />
        <input className="field" placeholder="中文姓名" value={form.chinese_name} onChange={(e) => updateField("chinese_name", e.target.value)} required />
        <input className="field" placeholder="英文姓名" value={form.english_name} onChange={(e) => updateField("english_name", e.target.value)} />
        <input className="field" placeholder="工種" value={form.job_type} onChange={(e) => updateField("job_type", e.target.value)} />
        <input className="field" type="number" placeholder="底薪 BASE" value={form.base_salary} onChange={(e) => updateField("base_salary", e.target.value)} />
        <select className="field" value={form.template_id} onChange={(e) => updateField("template_id", e.target.value)}>
          <option value="">不使用模板</option>
          {templates.items.map((template) => (
            <option key={template.id} value={template.id}>{template.name}</option>
          ))}
        </select>
        <input className="field" placeholder="個別公式" value={form.custom_formula} onChange={(e) => updateField("custom_formula", e.target.value)} />
        <input className="field" placeholder="匯率類型" value={form.rate_type} onChange={(e) => updateField("rate_type", e.target.value)} />
        <input className="field" type="date" value={form.hire_date} onChange={(e) => updateField("hire_date", e.target.value)} />
        <select className="field" value={form.status} onChange={(e) => updateField("status", e.target.value)}>
          <option value="Active">Active</option>
          <option value="Inactive">Inactive</option>
        </select>
        <input className="field md:col-span-2" placeholder="備註" value={form.note} onChange={(e) => updateField("note", e.target.value)} />
        <button className="btn btn-primary md:col-span-4" disabled={saving} type="submit">新增員工</button>
      </form>

      <div className="overflow-x-auto border border-slate-700">
        <table className="min-w-full border-collapse bg-slate-900">
          <thead>
            <tr>
              {["員工ID", "中文姓名", "工種", "底薪", "模板", "個別公式", "狀態", "操作"].map((label) => (
                <th className="table-head" key={label}>{label}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {employees.items.map((employee) => (
              <tr key={employee.id}>
                <td className="table-cell">{employee.id}</td>
                <td className="table-cell">{employee.chinese_name}</td>
                <td className="table-cell">
                  <input className="table-input" defaultValue={employee.job_type} onBlur={(e) => handleInlineUpdate(employee, "job_type", e.target.value)} />
                </td>
                <td className="table-cell">
                  <input className="table-input" type="number" defaultValue={employee.base_salary} onBlur={(e) => handleInlineUpdate(employee, "base_salary", e.target.value)} />
                </td>
                <td className="table-cell">{employee.template_id || "-"}</td>
                <td className="table-cell max-w-xs truncate">{employee.custom_formula || "-"}</td>
                <td className="table-cell">{employee.status}</td>
                <td className="table-cell">
                  <button className="btn mr-2" type="button" disabled={exporting} onClick={() => handleExport(employee.id)}>匯出</button>
                  <button className="btn" type="button" onClick={() => handleDelete(employee.id)}>刪除</button>
                </td>
              </tr>
            ))}
            {employees.items.length === 0 && !employees.loading ? (
              <tr><td className="table-cell text-slate-400" colSpan="8">未有員工資料</td></tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </section>
  );
}
