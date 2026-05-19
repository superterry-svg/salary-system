export default function StatusMessage({ loading, error }) {
  if (loading) {
    return <div className="border border-slate-700 bg-slate-900 px-4 py-3 text-sm text-slate-300">載入中...</div>;
  }

  if (error) {
    return <div className="border border-red-700 bg-red-950 px-4 py-3 text-sm text-red-200">{error}</div>;
  }

  return null;
}
