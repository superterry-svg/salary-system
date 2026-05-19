import { useCallback, useMemo, useState } from "react";
import PageHeader from "../components/PageHeader";
import StatusMessage from "../components/StatusMessage";
import { useApiList } from "../hooks/useApiList";
import { listEmployees } from "../services/employees";
import { listPayrollInputs } from "../services/payrollInputs";
import { calculatePayroll, listPayrollResults } from "../services/payrollResults";
import { getErrorMessage } from "../services/api";
import { exportPayrollMonth } from "../services/excel";

export default function PayrollResultsPage() {
  const fetchResults = useCallback(() => listPayrollResults(), []);
  const fetchInputs = useCallback(() => listPayrollInputs(), []);
  const fetchEmployees = useCallback(() => listEmployees(), []);
  const results = useApiList(fetchResults);
  const inputs = useApiList(fetchInputs);
  const employees = useApiList(fetchEmployees);
  const [exportMonth, setExportMonth] = useState(new Date().toISOString().slice(0, 7));
  const [exporting, setExporting] = useState(false);

  const resultInputIds = useMemo(() => new Set(results.items.map((item) => item.payroll_input_id)), [results.items]);
  const employeeMap = useMemo(() => {
    return Object.fromEntries(employees.items.map((employee) => [employee.id, employee]));
  }, [employees.items]);

  async function handleCalculate(id) {
    results.setError("");
    try {
      await calculatePayroll(id);
      await results.reload();
    } catch (error) {
      results.setError(getErrorMessage(error));
    }
  }

  async function handleExport() {
    setExporting(true);
    results.setError("");
    try {
      await exportPayrollMonth(exportMonth);
    } catch (error) {
      results.setError(getErrorMessage(error));
    } finally {
      setExporting(false);
    }
  }

  return (
    <section>
      <PageHeader
        title="工資結果"
        actions={
          <>
            <input className="field w-40" type="month" value={exportMonth} onChange={(e) => setExportMonth(e.target.value)} />
            <button className="btn" type="button" disabled={exporting || !exportMonth} onClick={handleExport}>匯出指定月份</button>
          </>
        }
      />
      <StatusMessage loading={results.loading || inputs.loading || employees.loading} error={results.error || inputs.error || employees.error} />

      <div className="panel mb-5 p-4">
        <div className="mb-3 text-sm font-semibold text-slate-200">待計算輸入</div>
        <div className="overflow-x-auto border border-slate-700">
          <table className="min-w-full border-collapse bg-slate-900">
            <thead>
              <tr>
                {["輸入ID", "員工", "月份", "X", "BONUS", "LOAN", "狀態", "操作"].map((label) => (
                  <th className="table-head" key={label}>{label}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {inputs.items.map((input) => (
                <tr key={input.id}>
                  <td className="table-cell">{input.id}</td>
                  <td className="table-cell">{employeeMap[input.employee_id]?.chinese_name || input.employee_id}</td>
                  <td className="table-cell">{input.payroll_month}</td>
                  <td className="table-cell">{input.x}</td>
                  <td className="table-cell">{input.bonus}</td>
                  <td className="table-cell">{input.loan}</td>
                  <td className="table-cell">{resultInputIds.has(input.id) ? "已計算" : "未計算"}</td>
                  <td className="table-cell">
                    <button className="btn btn-primary" type="button" onClick={() => handleCalculate(input.id)}>
                      {resultInputIds.has(input.id) ? "重新計算" : "計算"}
                    </button>
                  </td>
                </tr>
              ))}
              {inputs.items.length === 0 && !inputs.loading ? (
                <tr><td className="table-cell text-slate-400" colSpan="8">未有可計算資料</td></tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </div>

      <div className="overflow-x-auto border border-slate-700">
        <table className="min-w-full border-collapse bg-slate-900">
          <thead>
            <tr>
              {["結果ID", "員工", "月份", "最終工資", "公式 Snapshot", "輸入 Snapshot", "時間"].map((label) => (
                <th className="table-head" key={label}>{label}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {results.items.map((result) => (
              <tr key={result.id}>
                <td className="table-cell">{result.id}</td>
                <td className="table-cell">{employeeMap[result.employee_id]?.chinese_name || result.employee_id}</td>
                <td className="table-cell">{result.payroll_month}</td>
                <td className="table-cell font-semibold text-cyan-300">{result.result_amount}</td>
                <td className="table-cell max-w-xs truncate">{result.formula_used}</td>
                <td className="table-cell max-w-md truncate">{result.input_snapshot}</td>
                <td className="table-cell">{result.created_at}</td>
              </tr>
            ))}
            {results.items.length === 0 && !results.loading ? (
              <tr><td className="table-cell text-slate-400" colSpan="7">未有工資結果</td></tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </section>
  );
}
