"use client";

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area, AreaChart } from "recharts";
import type { YearlyRevenue } from "@/lib/types";
import { formatCurrency } from "@/lib/utils";

interface Props {
  projections: YearlyRevenue[];
  best?: number;
  worst?: number;
}

export function RevenueChart({ projections, best, worst }: Props) {
  if (!projections || projections.length === 0) return null;

  const data = projections.map((p) => ({
    year: `Y${p.year}`,
    "Base Revenue": Math.round(p.revenue),
    "Best Case": best && p.year === 3 ? Math.round(best) : undefined,
    "Worst Case": worst && p.year === 3 ? Math.round(worst) : undefined,
    MRR: Math.round(p.mrr),
    Customers: p.customers,
  }));

  return (
    <div className="bg-bg-card border border-slate-700 rounded-2xl p-6">
      <h3 className="text-sm font-semibold text-white mb-4">Revenue Projections (5-Year)</h3>
      <ResponsiveContainer width="100%" height={260}>
        <AreaChart data={data} margin={{ top: 5, right: 10, bottom: 5, left: 10 }}>
          <defs>
            <linearGradient id="revenueGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#6366F1" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#6366F1" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="year" tick={{ fill: "#64748b", fontSize: 12 }} axisLine={false} tickLine={false} />
          <YAxis tickFormatter={(v) => formatCurrency(v, true)} tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
          <Tooltip
            contentStyle={{ background: "#0F1727", border: "1px solid #1e293b", borderRadius: "8px", color: "#fff" }}
            formatter={(value) => formatCurrency(Number(value ?? 0))}
          />
          <Legend wrapperStyle={{ color: "#94a3b8", fontSize: 12 }} />
          <Area type="monotone" dataKey="Base Revenue" stroke="#6366F1" fill="url(#revenueGrad)" strokeWidth={2} dot={{ fill: "#6366F1", r: 4 }} />
          <Line type="monotone" dataKey="MRR" stroke="#10B981" strokeWidth={1.5} strokeDasharray="4 4" dot={false} />
        </AreaChart>
      </ResponsiveContainer>

      {/* Scenario comparison */}
      {best && worst && (
        <div className="grid grid-cols-3 gap-3 mt-4">
          {[
            { label: "Best Case Y3", value: best, color: "text-green-400" },
            { label: "Base Case Y3", value: projections[2]?.revenue ?? 0, color: "text-accent" },
            { label: "Worst Case Y3", value: worst, color: "text-red-400" },
          ].map((s) => (
            <div key={s.label} className="bg-bg-dark rounded-lg p-3 text-center">
              <p className="text-xs text-slate-500 mb-1">{s.label}</p>
              <p className={`text-lg font-bold ${s.color}`}>{formatCurrency(s.value, true)}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
