"use client";

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";
import { formatCurrency } from "@/lib/utils";

interface Props {
  financial: Record<string, unknown>;
}

export function ScenarioChart({ financial }: Props) {
  const projections = (financial?.revenue_projections ?? []) as Array<{ year: number; revenue: number; mrr: number }>;
  if (!projections.length) return null;

  const best = (financial?.best_case_revenue_y3 as number) ?? 0;
  const worst = (financial?.worst_case_revenue_y3 as number) ?? 0;

  const data = projections.map((p) => ({
    year: `Y${p.year}`,
    "Projected Revenue": Math.round(p.revenue),
  }));

  return (
    <div className="bg-bg-card border border-slate-700 rounded-xl p-5">
      <h3 className="text-sm font-semibold text-white mb-3">Updated Revenue Projection</h3>
      <ResponsiveContainer width="100%" height={220}>
        <LineChart data={data} margin={{ top: 5, right: 10, bottom: 5, left: 10 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="year" tick={{ fill: "#64748b", fontSize: 12 }} axisLine={false} tickLine={false} />
          <YAxis tickFormatter={(v) => formatCurrency(v, true)} tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
          <Tooltip
            contentStyle={{ background: "#0F1727", border: "1px solid #1e293b", borderRadius: "8px", color: "#fff" }}
            formatter={(value) => formatCurrency(Number(value ?? 0))}
          />
          <Legend wrapperStyle={{ color: "#94a3b8", fontSize: 12 }} />
          <Line type="monotone" dataKey="Projected Revenue" stroke="#6366F1" strokeWidth={2.5} dot={{ fill: "#6366F1", r: 5 }} />
        </LineChart>
      </ResponsiveContainer>
      {best > 0 && worst > 0 && (
        <div className="grid grid-cols-2 gap-3 mt-3">
          <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-2.5 text-center">
            <p className="text-xs text-green-400/60">Best Case Y3</p>
            <p className="text-base font-bold text-green-400">{formatCurrency(best, true)}</p>
          </div>
          <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-2.5 text-center">
            <p className="text-xs text-red-400/60">Worst Case Y3</p>
            <p className="text-base font-bold text-red-400">{formatCurrency(worst, true)}</p>
          </div>
        </div>
      )}
    </div>
  );
}
