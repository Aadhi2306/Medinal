import { NavLink, Outlet } from "react-router-dom";
import { logout } from "../services/auth";

const navigation = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/patient-analytics", label: "Patient Analytics" },
  { to: "/readmission-prediction", label: "Readmission Prediction" },
  { to: "/documents", label: "Documents" },
  { to: "/ai-assistant", label: "AI Assistant" },
  { to: "/ai-monitoring", label: "AI Monitoring" },
  { to: "/pipeline-monitoring", label: "Pipeline Monitoring" },
];

export default function AppShell() {
  const user = JSON.parse(sessionStorage.getItem("mediintel_user") || "{}");

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-4">
        <div>
          <span className="font-semibold">MediIntel</span>
          {user.email && <span className="ml-3 text-sm text-slate-500">{user.email} ({user.role})</span>}
        </div>
        <button
          type="button"
          onClick={logout}
          className="rounded border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-100"
        >
          Logout
        </button>
      </header>

      <div className="border-b border-amber-300 bg-amber-100 px-6 py-2 text-center text-sm font-medium text-amber-950">
        Prototype Only: Uses synthetic/de-identified data. Not for clinical diagnosis or medical decisions.
      </div>

      <div className="flex min-h-[calc(100vh-104px)]">
        <aside className="w-64 border-r border-slate-200 bg-white p-4">
          <nav className="space-y-1">
            {navigation.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `block rounded px-3 py-2 text-sm ${
                    isActive ? "bg-blue-50 font-medium text-blue-700" : "text-slate-700 hover:bg-slate-100"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </aside>
        <main className="flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
