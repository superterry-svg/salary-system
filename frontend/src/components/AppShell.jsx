const navItems = [
  { key: "employees", label: "員工管理" },
  { key: "templates", label: "工資模板" },
  { key: "inputs", label: "每月工資輸入" },
  { key: "results", label: "工資結果" },
];

export default function AppShell({ activePage, onPageChange, children }) {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800 bg-slate-900">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 px-4 py-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="text-lg font-semibold text-white">工資管理系統</div>
            <div className="text-sm text-slate-400">Offline Payroll MVP</div>
          </div>
          <nav className="flex flex-wrap gap-2">
            {navItems.map((item) => (
              <button
                key={item.key}
                className={`btn ${activePage === item.key ? "btn-primary" : ""}`}
                onClick={() => onPageChange(item.key)}
                type="button"
              >
                {item.label}
              </button>
            ))}
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-6">{children}</main>
    </div>
  );
}
