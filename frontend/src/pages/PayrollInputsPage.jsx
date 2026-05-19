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
import { importPayrollExcel } from "../services/excel";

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
  const [importing, setImporting] = useState(false);
  const [confirmImport, setConfirmImport] = useState(false);
  const [importErrors, setImportErrors] = useState([]);
  const [importSummary, setImportSummary] = useState("");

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

  async function handleImport(event) {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }
    setImporting(true);
    setImportErrors([]);
    setImportSummary("");
    payrollInputs.setError("");
    try {
      const result = await importPayrollExcel(file, confirmImport);
      setImportErrors(result.errors || []);
      setImportSummary(`新增 ${result.imported_count} 筆，更新 ${result.updated_count} 筆`);
      await payrollInputs.reload();
    } catch (error) {
      payrollInputs.setError(getErrorMessage(error));
    } finally {
      setImporting(false);
      event.target.value = "";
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

      <div className="panel mb-5 flex flex-col gap-3 p-4 md:flex-row md:items-center">
        <label className="flex items-center gap-2 text-sm text-slate-200">
          <input type="checkbox" checked={confirmImport} onChange={(e) => setConfirmImport(e.target.checked)} />
          匯入時覆蓋已有月份資料
        </label>
        <label className="btn cursor-pointer">
          {importing ? "匯入中..." : "匯入 Excel"}
          <input className="hidden" type="file" accept=".xlsx" disabled={importing} onChange={handleImport} />
        </label>
        {importSummary ? <div className="text-sm text-cyan-300">{importSummary}</div> : null}
      </div>

      {importErrors.length ? (
        <div className="mb-5 border border-amber-700 bg-amber-950 p-4 text-sm text-amber-100">
          <div className="mb-2 font-semibold">匯入錯誤列</div>
          <div className="grid gap-1">
            {importErrors.map((item) => (
              <div key={`${item.row}-${item.message}`}>第 {item.row} 列：{item.message}</div>
            ))}
          </div>
        </div>
      ) : null}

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
