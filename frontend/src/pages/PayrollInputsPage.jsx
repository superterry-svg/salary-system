import { useCallback, useMemo, useState } from "react";
import PageHeader from "../components/PageHeader";
import StatusMessage from "../components/StatusMessage";
import { useApiList } from "../hooks/useApiList";
import { listEmployees } from "../services/employees";
import { getErrorMessage } from "../services/api";
import {
  createPayrollInput,
  deletePayrollInput,
  listPayrollInputs,
  updatePayrollInput,
} from "../services/payrollInputs";

const numericFields = ["x", "ot", "bonus", "night", "loan", "late", "holiday", "rate", "extra"];

function createDraftRow(index) {
  return {
    local_id: `row-${Date.now()}-${index}`,
    employee_id: "",
    payroll_month: new Date().toISOString().slice(0, 7),
    x: 0,
    ot: 0,
    bonus: 0,
    night: 0,
    loan: 0,
    late: 0,
    holiday: 0,
    rate: 1,
    extra: 0,
    note: "",
  };
}

export default function PayrollInputsPage() {
  const fetchInputs = useCallback(() => listPayrollInputs(), []);
  const fetchEmployees = useCallback(() => listEmployees(), []);
  const payrollInputs = useApiList(fetchInputs);
  const employees = useApiList(fetchEmployees);
  const [draftRows, setDraftRows] = useState([createDraftRow(0), createDraftRow(1), createDraftRow(2)]);
  const [saving, setSaving] = useState(false);

  const employeeMap = useMemo(() => {
    return Object.fromEntries(employees.items.map((employee) => [employee.id, employee]));
  }, [employees.items]);

  function updateDraft(localId, field, value) {
    setDraftRows((rows) =>
      rows.map((row) =>
        row.local_id === localId
          ? { ...row, [field]: numericFields.includes(field) ? Number(value || 0) : value }
          : row,
      ),
    );
  }

  function addDraftRows() {
    setDraftRows((rows) => [...rows, createDraftRow(rows.length), createDraftRow(rows.length + 1)]);
  }

  async function saveDraftRows() {
    setSaving(true);
    payrollInputs.setError("");
    try {
      const rowsToSave = draftRows.filter((row) => row.employee_id && row.payroll_month);
      for (const row of rowsToSave) {
        const { local_id, ...payload } = row;
        await createPayrollInput(payload);
      }
      setDraftRows([createDraftRow(0), createDraftRow(1), createDraftRow(2)]);
      await payrollInputs.reload();
    } catch (error) {
      payrollInputs.setError(getErrorMessage(error));
    } finally {
      setSaving(false);
    }
  }

  async function handleInlineUpdate(row, field, value) {
    payrollInputs.setError("");
    try {
      await updatePayrollInput(row.id, {
        [field]: numericFields.includes(field) ? Number(value || 0) : value,
      });
      await payrollInputs.reload();
    } catch (error) {
      payrollInputs.setError(getErrorMessage(error));
    }
  }

  async function handleDelete(id) {
    payrollInputs.setError("");
    try {
      await deletePayrollInput(id);
      await payrollInputs.reload();
    } catch (error) {
      payrollInputs.setError(getErrorMessage(error));
    }
  }

  return (
    <section>
      <PageHeader
        title="每月工資輸入"
        actions={
          <>
            <button className="btn" type="button" onClick={addDraftRows}>新增兩行</button>
            <button className="btn btn-primary" type="button" disabled={saving} onClick={saveDraftRows}>批量保存</button>
          </>
        }
      />
      <StatusMessage loading={payrollInputs.loading || employees.loading} error={payrollInputs.error || employees.error} />

      <div className="mb-6 overflow-x-auto border border-slate-700">
        <table className="min-w-full border-collapse bg-slate-900">
          <thead>
            <tr>
              {["員工", "月份", "X", "OT", "BONUS", "NIGHT", "LOAN", "LATE", "HOLIDAY", "RATE", "EXTRA", "備註"].map((label) => (
                <th className="table-head" key={label}>{label}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {draftRows.map((row) => (
              <tr key={row.local_id}>
                <td className="table-cell min-w-48">
                  <select className="table-input" value={row.employee_id} onChange={(e) => updateDraft(row.local_id, "employee_id", e.target.value)}>
                    <option value="">選擇員工</option>
                    {employees.items.map((employee) => (
                      <option key={employee.id} value={employee.id}>{employee.id} {employee.chinese_name}</option>
                    ))}
                  </select>
                </td>
                <td className="table-cell"><input className="table-input" type="month" value={row.payroll_month} onChange={(e) => updateDraft(row.local_id, "payroll_month", e.target.value)} /></td>
                {numericFields.map((field) => (
                  <td className="table-cell" key={field}>
                    <input className="table-input" type="number" value={row[field]} onChange={(e) => updateDraft(row.local_id, field, e.target.value)} />
                  </td>
                ))}
                <td className="table-cell min-w-48"><input className="table-input" value={row.note} onChange={(e) => updateDraft(row.local_id, "note", e.target.value)} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="overflow-x-auto border border-slate-700">
        <table className="min-w-full border-collapse bg-slate-900">
          <thead>
            <tr>
              {["ID", "員工", "月份", "X", "BONUS", "LOAN", "RATE", "備註", "操作"].map((label) => (
                <th className="table-head" key={label}>{label}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {payrollInputs.items.map((row) => (
              <tr key={row.id}>
                <td className="table-cell">{row.id}</td>
                <td className="table-cell">{employeeMap[row.employee_id]?.chinese_name || row.employee_id}</td>
                <td className="table-cell">{row.payroll_month}</td>
                <td className="table-cell"><input className="table-input" type="number" defaultValue={row.x} onBlur={(e) => handleInlineUpdate(row, "x", e.target.value)} /></td>
                <td className="table-cell"><input className="table-input" type="number" defaultValue={row.bonus} onBlur={(e) => handleInlineUpdate(row, "bonus", e.target.value)} /></td>
                <td className="table-cell"><input className="table-input" type="number" defaultValue={row.loan} onBlur={(e) => handleInlineUpdate(row, "loan", e.target.value)} /></td>
                <td className="table-cell"><input className="table-input" type="number" defaultValue={row.rate} onBlur={(e) => handleInlineUpdate(row, "rate", e.target.value)} /></td>
                <td className="table-cell">{row.note || "-"}</td>
                <td className="table-cell"><button className="btn" type="button" onClick={() => handleDelete(row.id)}>刪除</button></td>
              </tr>
            ))}
            {payrollInputs.items.length === 0 && !payrollInputs.loading ? (
              <tr><td className="table-cell text-slate-400" colSpan="9">未有每月工資輸入</td></tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </section>
  );
}
