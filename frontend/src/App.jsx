import { Navigate, Route, Routes } from "react-router-dom";
import AppShell from "./components/AppShell";
import ProtectedRoute from "./components/ProtectedRoute";
import LoginPage from "./pages/LoginPage";
import PlaceholderPage from "./pages/PlaceholderPage";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<AppShell />}>
          <Route path="/dashboard" element={<PlaceholderPage title="Dashboard" />} />
          <Route path="/patient-analytics" element={<PlaceholderPage title="Patient Analytics" />} />
          <Route path="/readmission-prediction" element={<PlaceholderPage title="Readmission Prediction" />} />
          <Route path="/documents" element={<PlaceholderPage title="Documents" />} />
          <Route path="/ai-assistant" element={<PlaceholderPage title="AI Assistant" />} />
          <Route path="/ai-monitoring" element={<PlaceholderPage title="AI Monitoring" />} />
          <Route path="/pipeline-monitoring" element={<PlaceholderPage title="Pipeline Monitoring" />} />
        </Route>
      </Route>
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
