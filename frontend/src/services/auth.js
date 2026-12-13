const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function login(email, password) {
  const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });

  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.detail || "Login failed");
  }
  return body;
}

export function logout() {
  sessionStorage.removeItem("mediintel_access_token");
  sessionStorage.removeItem("mediintel_user");
  window.location.assign("/login");
}

export async function apiFetch(path, options = {}) {
  const token = sessionStorage.getItem("mediintel_access_token");
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(options.headers || {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
  });

  if (response.status === 401) {
    logout();
  }
  return response;
}
