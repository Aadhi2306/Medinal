import { apiFetch } from "./auth";

export async function fetchAnalyticsOverview(ageBand) {
  const params = ageBand ? `?age_band=${encodeURIComponent(ageBand)}` : "";
  const response = await apiFetch(`/api/analytics/overview${params}`);
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.detail || "Analytics data could not be loaded");
  }
  return body;
}
