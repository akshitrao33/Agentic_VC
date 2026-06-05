"use client";

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";
import type { FinancialModel } from "@/lib/types";
import { formatCurrency } from "@/lib/utils";

interface Props {
  financial: FinancialModel;
}

export function BurnRateChart({ financial }: Props) {
  if (!financial) return null;

  const costs = financial.cost_breakdown ?? {};
  const data = [
    { name: "Engineering", value: Math.round(costs.engineering ?? 0), color: "#6366F1" },
    { name: "Marketing", value: Math.round(costs.marketing ?? 0), color: "#EC4899" },
    { name: "Operations", value: Math.round(costs.operations ?? 0), color: "#0EA5E9" },
    { name: "Infrastructure", value: Math.round(costs.infrastructure ?? 0), color: "#A855F7" },
    { name: "Legal", value: Math.round(costs.legal ?? 0), color: "#64748B" },
  ].filter((d) => d.value > 0);

  const keyMetrics = [
    { label: "Monthly Burn", value: formatCurrency(financial.burn_rate_monthly ?? 0) },
    { label: "Runway", value: `${(financial.runway_months ?? 0).toFixed(1)} months` },
    { label: "Break-even Month", value: financial.break_even_month ? `Month ${financial.break_even_month}` : "TBD" },
    { label: "Gross Margin", value: `${(financial.gross_margin_pct ?? 0).toFixed(0)}%` },
  ];

  return (
    <div className="bg-bg-card border border-slate-700 rounded-2xl p-6">
      <h3 className="text-sm font-semibold text-white mb-4">Monthly Cost Breakdown & Burn Rate</h3>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
        {keyMetrics.map((m) => (
          <div key={m.label} className="bg-bg-dark rounded-lg p-3 text-center">
            <p className="text-xs text-slate-500 mb-1">{m.label}</p>
            <p className="text-base font-bold text-white">{m.value}</p>
          </div>
        ))}
      </div>
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={data} margin={{ top: 5, right: 10, bottom: 5, left: 10 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="name" tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
          <YAxis tickFormatter={(v) => formatCurrency(v, true)} tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
          <Tooltip
            contentStyle={{ background: "#0F1727", border: "1px solid #1e293b", borderRadius: "8px", color: "#fff" }}
            formatter={(value) => formatCurrency(Number(value ?? 0))}
          />
          <Bar dataKey="value" radius={[4, 4, 0, 0]}>
            {data.map((entry, index) => (
              <Cell key={index} fill={entry.color} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
