import { useCallback, useState } from "react";
import PageHeader from "../components/PageHeader";
import StatusMessage from "../components/StatusMessage";
import { useApiList } from "../hooks/useApiList";
import { createTemplate, deleteTemplate, listTemplates, updateTemplate } from "../services/templates";
import { getErrorMessage } from "../services/api";

const emptyForm = {
  id: "",
  name: "",
  formula: "",
  note: "",
};

export default function TemplatesPage() {
  const fetchTemplates = useCallback(() => listTemplates(), []);
  const templates = useApiList(fetchTemplates);
  const [form, setForm] = useState(emptyForm);
  const [saving, setSaving] = useState(false);

  function updateField(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    templates.setError("");
    try {
      await createTemplate(form);
      setForm(emptyForm);
      await templates.reload();
    } catch (error) {
      templates.setError(getErrorMessage(error));
    } finally {
      setSaving(false);
    }
  }

  async function handleInlineUpdate(template, field, value) {
    templates.setError("");
    try {
      await updateTemplate(template.id, { [field]: value });
      await templates.reload();
    } catch (error) {
      templates.setError(getErrorMessage(error));
    }
  }

  async function handleDelete(id) {
    templates.setError("");
    try {
      await deleteTemplate(id);
      await templates.reload();
    } catch (error) {
      templates.setError(getErrorMessage(error));
    }
  }

  return (
    <section>
      <PageHeader title="工資模板" />
      <StatusMessage loading={templates.loading} error={templates.error} />

      <form className="panel mb-5 grid gap-3 p-4 md:grid-cols-4" onSubmit={handleSubmit}>
        <input className="field" placeholder="模板ID" value={form.id} onChange={(e) => updateField("id", e.target.value)} required />
        <input className="field" placeholder="模板名稱" value={form.name} onChange={(e) => updateField("name", e.target.value)} required />
        <input className="field md:col-span-2" placeholder="公式，例如 X * 1.5 + BASE" value={form.formula} onChange={(e) => updateField("formula", e.target.value)} required />
        <input className="field md:col-span-3" placeholder="備註" value={form.note} onChange={(e) => updateField("note", e.target.value)} />
        <button className="btn btn-primary" disabled={saving} type="submit">新增模板</button>
      </form>

      <div className="overflow-x-auto border border-slate-700">
        <table className="min-w-full border-collapse bg-slate-900">
          <thead>
            <tr>
              {["模板ID", "模板名稱", "公式", "備註", "操作"].map((label) => (
                <th className="table-head" key={label}>{label}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {templates.items.map((template) => (
              <tr key={template.id}>
                <td className="table-cell">{template.id}</td>
                <td className="table-cell">
                  <input className="table-input" defaultValue={template.name} onBlur={(e) => handleInlineUpdate(template, "name", e.target.value)} />
                </td>
                <td className="table-cell min-w-72">
                  <input className="table-input" defaultValue={template.formula} onBlur={(e) => handleInlineUpdate(template, "formula", e.target.value)} />
                </td>
                <td className="table-cell">
                  <input className="table-input" defaultValue={template.note} onBlur={(e) => handleInlineUpdate(template, "note", e.target.value)} />
                </td>
                <td className="table-cell">
                  <button className="btn" type="button" onClick={() => handleDelete(template.id)}>刪除</button>
                </td>
              </tr>
            ))}
            {templates.items.length === 0 && !templates.loading ? (
              <tr><td className="table-cell text-slate-400" colSpan="5">未有模板資料</td></tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </section>
  );
}
