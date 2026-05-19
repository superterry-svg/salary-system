import { useState } from "react";
import AppShell from "./components/AppShell";
import EmployeesPage from "./pages/EmployeesPage";
import PayrollInputsPage from "./pages/PayrollInputsPage";
import PayrollResultsPage from "./pages/PayrollResultsPage";
import TemplatesPage from "./pages/TemplatesPage";

const pages = {
  employees: <EmployeesPage />,
  templates: <TemplatesPage />,
  inputs: <PayrollInputsPage />,
  results: <PayrollResultsPage />,
};

export default function App() {
  const [activePage, setActivePage] = useState("employees");

  return (
    <AppShell activePage={activePage} onPageChange={setActivePage}>
      {pages[activePage]}
    </AppShell>
  );
}
