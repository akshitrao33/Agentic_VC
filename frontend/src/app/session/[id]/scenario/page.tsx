"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { cn, formatCurrency, getDecisionColor, getDecisionBg } from "@/lib/utils";
import { ScenarioChart } from "@/components/charts/ScenarioChart";

interface ScenarioResult {
  financial_model: Record<string, unknown>;
  delta: { revenue_y3_change_pct: number; runway_change_months: number; cac_change: number };
  impact_assessment: { severity: string; messages: string[]; updated_investment_signal: string };
}

const SliderRow = ({
  label, value, min, max, step, format, onChange,
}: { label: string; value: number; min: number; max: number; step: number; format: (v: number) => string; onChange: (v: number) => void }) => (
  <div className="space-y-2">
    <div className="flex items-center justify-between">
      <span className="text-xs font-medium text-slate-300">{label}</span>
      <span className="text-xs font-mono text-accent bg-accent/10 px-2 py-0.5 rounded">{format(value)}</span>
    </div>
    <input type="range" min={min} max={max} step={step} value={value}
      onChange={(e) => onChange(Number(e.target.value))}
      className="w-full" />
    <div className="flex justify-between text-[10px] text-slate-600">
      <span>{format(min)}</span><span>{format(max)}</span>
    </div>
  </div>
);

export default function ScenarioPage() {
  const { id: sessionId } = useParams<{ id: string }>();
  const router = useRouter();
  const [params, setParams] = useState({
    marketing_budget_multiplier: 1.0,
    pricing_multiplier: 1.0,
    market_growth_rate: 0.15,
    competitor_entered: false,
    team_size_change: 0,
  });
  const [result, setResult] = useState<ScenarioResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const set = (k: string, v: unknown) => setParams((p) => ({ ...p, [k]: v }));

  async function run() {
    setLoading(true); setError("");
    try { setResult(await api.simulateScenario({ session_id: sessionId, ...params }) as ScenarioResult); }
    catch (e) { setError(e instanceof Error ? e.message : "Failed"); }
    finally { setLoading(false); }
  }

  const decision = result?.impact_assessment?.updated_investment_signal;

  return (
    <div className="min-h-[calc(100vh-56px)]">

      {/* ── Page header ────────────────────────────────────────── */}
      <div className="border-b border-white/5 bg-bg-card/40 glass">
        <div className="max-w-screen-xl mx-auto px-6 py-5 flex items-center justify-between gap-4">
          <div>
            <button onClick={() => router.push(`/session/${sessionId}/report`)}
              className="text-xs text-slate-500 hover:text-slate-300 transition-colors mb-1 block">← Back to report</button>
            <h1 className="text-xl font-bold text-white">Scenario Simulator</h1>
            <p className="text-slate-500 text-xs mt-0.5">Adjust assumptions · see financial impact in real-time</p>
          </div>
        </div>
      </div>

      <div className="max-w-screen-xl mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">

          {/* ── Controls ─────────────────────────────────────── */}
          <div className="lg:col-span-2 space-y-5">
            <div className="bg-bg-card border border-slate-800 rounded-2xl p-6 space-y-6">
              <p className="section-label">Adjust Parameters</p>

              <SliderRow label="Marketing Budget" value={params.marketing_budget_multiplier}
                min={0.25} max={3} step={0.25} format={(v) => `${v.toFixed(2)}×`}
                onChange={(v) => set("marketing_budget_multiplier", v)} />

              <SliderRow label="Pricing" value={params.pricing_multiplier}
                min={0.5} max={3} step={0.1} format={(v) => `${v.toFixed(1)}×`}
                onChange={(v) => set("pricing_multiplier", v)} />

              <SliderRow label="Market Growth Rate" value={params.market_growth_rate}
                min={0.02} max={0.5} step={0.01} format={(v) => `${(v*100).toFixed(0)}%`}
                onChange={(v) => set("market_growth_rate", v)} />

              <SliderRow label="Team Size Change" value={params.team_size_change}
                min={-5} max={20} step={1}
                format={(v) => (v > 0 ? `+${v}` : `${v}`) + " people"}
                onChange={(v) => set("team_size_change", v)} />

              {/* Toggle */}
              <div className="pt-1 border-t border-slate-800">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-xs font-medium text-slate-300">Competitor Enters Market</p>
                    <p className="text-[10px] text-slate-600 mt-0.5">+40% CAC pressure</p>
                  </div>
                  <button onClick={() => set("competitor_entered", !params.competitor_entered)}
                    className={cn("relative w-11 h-6 rounded-full transition-colors flex-shrink-0",
                      params.competitor_entered ? "bg-red-500" : "bg-slate-700")}>
                    <span className={cn("absolute top-1 w-4 h-4 bg-white rounded-full shadow transition-transform",
                      params.competitor_entered ? "translate-x-6" : "translate-x-1")} />
                  </button>
                </div>
              </div>

              <button onClick={run} disabled={loading}
                className="w-full h-10 bg-accent hover:bg-accent-dark disabled:opacity-40 text-white text-sm font-semibold rounded-lg transition-all flex items-center justify-center gap-2">
                {loading
                  ? <><span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" /> Computing…</>
                  : "Run Scenario →"}
              </button>

              {error && <p className="text-red-400 text-xs">{error}</p>}
            </div>
          </div>

          {/* ── Results ──────────────────────────────────────── */}
          <div className="lg:col-span-3 space-y-4">
            {result ? (
              <>
                {/* Decision signal */}
                {decision && (
                  <div className={cn("p-4 rounded-2xl border flex items-center gap-4", getDecisionBg(decision))}>
                    <div className={cn("text-3xl font-black", getDecisionColor(decision))}>
                      {decision === "FUND" ? "✓" : decision === "REJECT" ? "✕" : "◎"}
                    </div>
                    <div>
                      <p className="text-xs text-slate-500 mb-0.5">Updated Investment Signal</p>
                      <p className={cn("text-lg font-bold", getDecisionColor(decision))}>{decision}</p>
                    </div>
                    <div className="ml-auto">
                      <span className={cn("text-xs px-2 py-1 rounded-lg font-medium",
                        result.impact_assessment.severity === "critical" ? "bg-red-500/15 text-red-400" :
                        result.impact_assessment.severity === "high" ? "bg-orange-500/15 text-orange-400" :
                        result.impact_assessment.severity === "medium" ? "bg-yellow-500/15 text-yellow-400" :
                        "bg-green-500/15 text-green-400"
                      )}>{result.impact_assessment.severity} impact</span>
                    </div>
                  </div>
                )}

                {/* Delta metrics */}
                <div className="grid grid-cols-3 gap-3">
                  {[
                    { label: "Revenue Y3",   val: `${result.delta.revenue_y3_change_pct > 0 ? "+" : ""}${result.delta.revenue_y3_change_pct.toFixed(1)}%`,   pos: result.delta.revenue_y3_change_pct >= 0 },
                    { label: "Runway",        val: `${result.delta.runway_change_months > 0 ? "+" : ""}${result.delta.runway_change_months.toFixed(1)}mo`,     pos: result.delta.runway_change_months >= 0 },
                    { label: "CAC Change",    val: `${result.delta.cac_change > 0 ? "+" : ""}$${result.delta.cac_change.toFixed(0)}`,                         pos: result.delta.cac_change <= 0 },
                  ].map((m) => (
                    <div key={m.label} className="bg-bg-card border border-slate-800 rounded-xl p-4 text-center">
                      <p className="text-[10px] text-slate-500 mb-1 uppercase tracking-wide">{m.label}</p>
                      <p className={cn("text-xl font-bold", m.pos ? "text-green-400" : "text-red-400")}>{m.val}</p>
                    </div>
                  ))}
                </div>

                {/* Impact messages */}
                {result.impact_assessment.messages.length > 0 && (
                  <div className="bg-bg-card border border-slate-800 rounded-xl p-5">
                    <p className="section-label mb-3">Impact Analysis</p>
                    <ul className="space-y-2.5">
                      {result.impact_assessment.messages.map((msg, i) => (
                        <li key={i} className="flex gap-2.5 text-sm text-slate-300">
                          <span className="text-accent mt-0.5 flex-shrink-0">→</span>{msg}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                <ScenarioChart financial={result.financial_model} />
              </>
            ) : (
              <div className="bg-bg-card border border-slate-800 border-dashed rounded-2xl h-80 flex flex-col items-center justify-center gap-3 text-slate-600">
                <span className="text-3xl">📈</span>
                <p className="text-sm">Adjust the parameters and click Run Scenario</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
