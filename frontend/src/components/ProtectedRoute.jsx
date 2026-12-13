import { Navigate, Outlet, useLocation } from "react-router-dom";

function hasUsableToken(token) {
  try {
    const payloadPart = token.split(".")[1];
    if (!payloadPart) {
      return false;
    }
    const payload = JSON.parse(
      atob(payloadPart.replace(/-/g, "+").replace(/_/g, "/")),
    );
    return typeof payload.exp === "number" && payload.exp * 1000 > Date.now();
  } catch {
    return false;
  }
}

export default function ProtectedRoute() {
  const location = useLocation();
  const token = sessionStorage.getItem("mediintel_access_token");

  if (!token || !hasUsableToken(token)) {
    sessionStorage.removeItem("mediintel_access_token");
    sessionStorage.removeItem("mediintel_user");
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  return <Outlet />;
}
