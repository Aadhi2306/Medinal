import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { fetchAnalyticsOverview } from "../services/analytics";

export default function AnalyticsPage({ title, compact = false }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");

    fetchAnalyticsOverview()
      .then((overview) => {
        if (active) {
          setData(overview);
        }
      })
      .catch((loadError) => {
        if (active) {
          setError(loadError.message);
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <section>
        <h1 className="text-2xl font-semibold">{title}</h1>
        <p className="mt-4 text-slate-600">Loading analytics...</p>
      </section>
    );
  }

  if (error) {
    return (
      <section>
        <h1 className="text-2xl font-semibold">{title}</h1>
        <div className="mt-4 rounded border border-amber-300 bg-amber-50 p-4 text-amber-900">
          {error}
        </div>
      </section>
    );
  }

  if (!data || data.total_encounters === 0) {
    return (
      <section>
        <h1 className="text-2xl font-semibold">{title}</h1>
        <p className="mt-4 text-slate-600">No processed analytics are available yet.</p>
      </section>
    );
  }

  const chartData = Object.entries(
    compact ? data.los_breakdown : data.age_breakdown,
  ).map(([label, item]) => ({
    label,
    encounters: item.total_encounters,
    readmissionRate: item.readmission_rate_30d * 100,
  }));

  return (
    <section>
      <h1 className="text-2xl font-semibold">{title}</h1>
      <div className="mt-4 grid gap-4 sm:grid-cols-2">
        <div className="rounded-lg border border-slate-200 bg-white p-4">
          <div className="text-sm text-slate-500">Total encounters</div>
          <div className="mt-1 text-3xl font-semibold">{data.total_encounters}</div>
        </div>
        <div className="rounded-lg border border-slate-200 bg-white p-4">
          <div className="text-sm text-slate-500">30-day readmission rate</div>
          <div className="mt-1 text-3xl font-semibold">
            {(data.readmission_rate_30d * 100).toFixed(1)}%
          </div>
        </div>
      </div>

      <div className="mt-6 rounded-lg border border-slate-200 bg-white p-4">
        <h2 className="mb-4 font-semibold">
          {compact ? "Length of stay breakdown" : "Age band breakdown"}
        </h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="label" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="encounters" fill="#2563eb" name="Encounters" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <p className="mt-4 text-sm text-slate-500">
        Pipeline last refreshed: {new Date(data.last_refreshed_at).toLocaleString()}
      </p>
    </section>
  );
}
