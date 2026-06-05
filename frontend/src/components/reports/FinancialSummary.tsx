"use client";

import type { FinancialModel } from "@/lib/types";
import { formatCurrency, cn } from "@/lib/utils";

interface Props {
  financial: FinancialModel;
}

export function FinancialSummary({ financial }: Props) {
  if (!financial) return null;

  const metrics = [
    { label: "Monthly Burn", value: formatCurrency(financial.burn_rate_monthly ?? 0), sub: "per month", color: "text-red-400" },
    { label: "Runway", value: `${(financial.runway_months ?? 0).toFixed(1)}mo`, sub: "at current burn", color: "text-yellow-400" },
    { label: "CAC", value: formatCurrency(financial.cac ?? 0), sub: "per customer", color: "text-blue-400" },
    { label: "LTV", value: formatCurrency(financial.ltv ?? 0), sub: "lifetime value", color: "text-accent" },
    { label: "LTV:CAC", value: `${(financial.ltv_cac_ratio ?? 0).toFixed(1)}x`, sub: "> 3x is healthy", color: (financial.ltv_cac_ratio ?? 0) >= 3 ? "text-green-400" : "text-red-400" },
    { label: "Gross Margin", value: `${(financial.gross_margin_pct ?? 0).toFixed(0)}%`, sub: "after COGS", color: (financial.gross_margin_pct ?? 0) >= 60 ? "text-green-400" : "text-yellow-400" },
    { label: "Break-even", value: financial.break_even_month ? `Month ${financial.break_even_month}` : "TBD", sub: "profitability", color: "text-slate-300" },
    { label: "Y1 Revenue", value: formatCurrency(financial.revenue_projections?.[0]?.revenue ?? 0, true), sub: "projection", color: "text-green-400" },
  ];

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {metrics.map((m) => (
          <div key={m.label} className="bg-bg-card border border-slate-700 rounded-xl p-4">
            <p className="text-xs text-slate-500 mb-1">{m.label}</p>
            <p className={cn("text-xl font-bold", m.color)}>{m.value}</p>
            <p className="text-xs text-slate-600 mt-0.5">{m.sub}</p>
          </div>
        ))}
      </div>

      {/* Monte Carlo */}
      {financial.monte_carlo_median && (
        <div className="bg-bg-card border border-slate-700 rounded-2xl p-5">
          <h3 className="text-sm font-semibold text-white mb-3">Monte Carlo Simulation — Year 3 Revenue</h3>
          <p className="text-xs text-slate-500 mb-4">Based on 500 simulated scenarios with variable CAC, churn, and market growth</p>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center">
              <p className="text-xs text-slate-500 mb-1">10th Percentile</p>
              <p className="text-lg font-bold text-red-400">{formatCurrency(financial.monte_carlo_p10 ?? 0, true)}</p>
              <p className="text-xs text-slate-600">Pessimistic</p>
            </div>
            <div className="text-center">
              <p className="text-xs text-slate-500 mb-1">Median</p>
              <p className="text-2xl font-bold text-white">{formatCurrency(financial.monte_carlo_median, true)}</p>
              <p className="text-xs text-slate-600">Most Likely</p>
            </div>
            <div className="text-center">
              <p className="text-xs text-slate-500 mb-1">90th Percentile</p>
              <p className="text-lg font-bold text-green-400">{formatCurrency(financial.monte_carlo_p90 ?? 0, true)}</p>
              <p className="text-xs text-slate-600">Optimistic</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
