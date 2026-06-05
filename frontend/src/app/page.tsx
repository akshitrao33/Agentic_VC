"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import type { StartupInput } from "@/lib/types";
import { cn } from "@/lib/utils";

const STAGES = ["idea", "mvp", "seed", "series_a"] as const;
const BUSINESS_MODELS = ["Subscription", "SaaS", "Marketplace", "E-commerce", "Freemium", "Enterprise", "Ad-supported"];
const INDUSTRIES = ["HealthTech", "FinTech", "EdTech", "RetailTech", "PropTech", "LegalTech", "AgriTech", "CleanTech", "Deep Tech", "Consumer", "B2B SaaS", "Other"];

const AGENT_ROSTER = [
  { name: "CEO", color: "#6366F1", role: "Strategy" },
  { name: "CTO", color: "#A855F7", role: "Technical" },
  { name: "CFO", color: "#10B981", role: "Finance" },
  { name: "CPO", color: "#F59E0B", role: "Product" },
  { name: "CMO", color: "#EC4899", role: "Growth" },
  { name: "VC",  color: "#EAB308", role: "Investor" },
  { name: "Legal", color: "#64748B", role: "Compliance" },
  { name: "Ops", color: "#0EA5E9", role: "Execution" },
  { name: "Risk", color: "#EF4444", role: "Risk" },
  { name: "Chair", color: "#8B5CF6", role: "Moderator" },
];

const HOW_IT_WORKS = [
  { step: "01", label: "Submit your idea", desc: "Describe your startup — the more context, the sharper the analysis." },
  { step: "02", label: "Boardroom convenes", desc: "10 AI executives independently analyse your idea in Round 1." },
  { step: "03", label: "Agents debate", desc: "CFO challenges Marketing on CAC. CTO challenges Risk on scalability." },
  { step: "04", label: "Vote & decide", desc: "Each agent votes FUND / REJECT / CONDITIONAL with reasoning." },
  { step: "05", label: "Get your report", desc: "Scorecard, financial model, competitor analysis, pitch deck — ready to download." },
];

const Field = ({ label, required, children }: { label: string; required?: boolean; children: React.ReactNode }) => (
  <div>
    <label className="block text-xs font-medium text-slate-400 mb-1.5 tracking-wide uppercase">
      {label}{required && <span className="text-accent ml-1">*</span>}
    </label>
    {children}
  </div>
);

const inputCls = "w-full bg-[#080D16] border border-slate-800 rounded-lg px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-600 focus:outline-none focus:border-accent/60 focus:ring-1 focus:ring-accent/20 transition-all";

export default function LandingPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState<StartupInput>({
    idea_text: "", industry: "", target_market: "",
    budget_usd: undefined, timeline_months: 12, team_size: 5,
    business_model: "", stage: "idea",
  });

  const update = (key: keyof StartupInput, val: unknown) =>
    setForm((f) => ({ ...f, [key]: val }));

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!form.idea_text.trim()) { setError("Please describe your startup idea."); return; }
    setError(""); setLoading(true);
    try {
      const { session_id } = await api.startAnalysis(form);
      router.push(`/session/${session_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start analysis");
      setLoading(false);
    }
  }

  return (
    <div className="min-h-[calc(100vh-56px)] flex">

      {/* ── LEFT PANEL — Hero ─────────────────────────────────── */}
      <div className="hidden lg:flex flex-col justify-between w-[45%] xl:w-[42%] px-12 xl:px-16 py-14 border-r border-white/5 relative overflow-hidden">

        {/* Subtle grid bg */}
        <div className="absolute inset-0 opacity-[0.03]"
          style={{ backgroundImage: "linear-gradient(#6366F1 1px,transparent 1px),linear-gradient(90deg,#6366F1 1px,transparent 1px)", backgroundSize: "48px 48px" }} />

        {/* Top content */}
        <div className="relative">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-accent/10 border border-accent/20 text-accent text-xs font-medium mb-8">
            <span className="w-1.5 h-1.5 rounded-full bg-accent animate-pulse" />
            AI Venture Studio · Production Grade
          </div>

          <h1 className="text-4xl xl:text-5xl font-bold leading-[1.1] tracking-tight mb-5">
            Your startup idea,{" "}
            <span className="text-transparent bg-clip-text bg-gradient-to-br from-accent via-violet-400 to-purple-400">
              stress-tested
            </span>
            {" "}by a full boardroom.
          </h1>
          <p className="text-slate-400 text-base leading-relaxed mb-10 max-w-sm">
            10 AI executives debate your startup across 4 structured rounds — then deliver an investment decision, financial model, and investor-ready pitch deck.
          </p>

          {/* How it works */}
          <div className="space-y-4">
            <p className="section-label mb-3">How it works</p>
            {HOW_IT_WORKS.map((h) => (
              <div key={h.step} className="flex items-start gap-3.5">
                <span className="flex-shrink-0 w-6 h-6 rounded-md bg-accent/15 border border-accent/20 flex items-center justify-center text-accent text-[10px] font-bold mt-0.5">
                  {h.step}
                </span>
                <div>
                  <p className="text-sm font-medium text-white">{h.label}</p>
                  <p className="text-xs text-slate-500 mt-0.5">{h.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Bottom — Agent roster */}
        <div className="relative">
          <p className="section-label mb-3">The board</p>
          <div className="flex flex-wrap gap-2">
            {AGENT_ROSTER.map((a) => (
              <div key={a.name} className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-slate-800 bg-white/[.03]">
                <span className="w-1.5 h-1.5 rounded-full" style={{ background: a.color }} />
                <span className="text-xs text-slate-300 font-medium">{a.name}</span>
                <span className="text-[10px] text-slate-600">{a.role}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ── RIGHT PANEL — Form ────────────────────────────────── */}
      <div className="flex-1 flex flex-col items-center justify-center px-6 sm:px-10 py-12 overflow-y-auto">

        {/* Mobile hero (shown on small screens only) */}
        <div className="lg:hidden mb-8 text-center">
          <p className="text-accent text-sm font-medium mb-2">AI Venture Studio</p>
          <h1 className="text-3xl font-bold mb-2">Stress-test your startup idea</h1>
          <p className="text-slate-400 text-sm">10 AI executives · 4 debate rounds · VC-grade output</p>
        </div>

        <div className="w-full max-w-lg">
          <div className="mb-7">
            <h2 className="text-xl font-bold text-white">Launch a boardroom analysis</h2>
            <p className="text-slate-500 text-sm mt-1">Fill in the details below. Only the idea is required.</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">

            {/* Idea */}
            <Field label="Startup Idea" required>
              <textarea
                value={form.idea_text}
                onChange={(e) => update("idea_text", e.target.value)}
                placeholder="e.g. An AI-powered fitness app that uses smartphone camera to generate personalised workout plans and correct form in real-time…"
                rows={4}
                className={cn(inputCls, "resize-none leading-relaxed")}
              />
            </Field>

            {/* Industry + Stage */}
            <div className="grid grid-cols-2 gap-3">
              <Field label="Industry">
                <select value={form.industry} onChange={(e) => update("industry", e.target.value)} className={inputCls}>
                  <option value="">Select…</option>
                  {INDUSTRIES.map((i) => <option key={i}>{i}</option>)}
                </select>
              </Field>
              <Field label="Stage">
                <select value={form.stage} onChange={(e) => update("stage", e.target.value)} className={inputCls}>
                  {STAGES.map((s) => <option key={s} value={s}>{s.replace("_", " ").toUpperCase()}</option>)}
                </select>
              </Field>
            </div>

            {/* Business model + Target market */}
            <div className="grid grid-cols-2 gap-3">
              <Field label="Business Model">
                <select value={form.business_model} onChange={(e) => update("business_model", e.target.value)} className={inputCls}>
                  <option value="">Select…</option>
                  {BUSINESS_MODELS.map((m) => <option key={m}>{m}</option>)}
                </select>
              </Field>
              <Field label="Target Market">
                <input type="text" value={form.target_market} onChange={(e) => update("target_market", e.target.value)}
                  placeholder="USA, Global…" className={inputCls} />
              </Field>
            </div>

            {/* Budget + Team + Timeline */}
            <div className="grid grid-cols-3 gap-3">
              <Field label="Budget (USD)">
                <input type="number" value={form.budget_usd ?? ""} placeholder="250000"
                  onChange={(e) => update("budget_usd", e.target.value ? Number(e.target.value) : undefined)}
                  className={inputCls} />
              </Field>
              <Field label="Team Size">
                <input type="number" value={form.team_size ?? ""} min={1} max={100}
                  onChange={(e) => update("team_size", Number(e.target.value))} className={inputCls} />
              </Field>
              <Field label="Timeline (mo)">
                <input type="number" value={form.timeline_months ?? ""} min={3} max={60}
                  onChange={(e) => update("timeline_months", Number(e.target.value))} className={inputCls} />
              </Field>
            </div>

            {/* Divider */}
            <div className="border-t border-slate-800" />

            {error && (
              <div className="text-red-400 text-sm bg-red-500/8 border border-red-500/20 rounded-lg px-4 py-2.5">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading || !form.idea_text.trim()}
              className="w-full h-11 bg-accent hover:bg-accent-dark disabled:opacity-40 disabled:cursor-not-allowed text-white text-sm font-semibold rounded-lg transition-all flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Assembling boardroom…
                </>
              ) : (
                <>Launch Boardroom Analysis <span className="opacity-70">→</span></>
              )}
            </button>

            <p className="text-center text-xs text-slate-600">
              Analysis takes 2–5 minutes · Results stream live · 100% free with Groq
            </p>
          </form>

          {/* Outputs strip */}
          <div className="mt-8 pt-6 border-t border-slate-800/70">
            <p className="section-label mb-3">What you get</p>
            <div className="grid grid-cols-2 gap-2.5">
              {[
                { icon: "⚖️", label: "Investment Decision", sub: "FUND / REJECT / CONDITIONAL" },
                { icon: "📊", label: "Financial Model", sub: "5-year · Monte Carlo" },
                { icon: "🎯", label: "Startup Scorecard", sub: "7 dimensions · 0-100" },
                { icon: "📄", label: "Investment Memo", sub: "VC-style PDF report" },
              ].map((f) => (
                <div key={f.label} className="flex items-start gap-2.5 p-3 rounded-lg border border-slate-800 bg-white/[.02]">
                  <span className="text-base mt-0.5">{f.icon}</span>
                  <div>
                    <p className="text-xs font-medium text-white">{f.label}</p>
                    <p className="text-[10px] text-slate-600 mt-0.5">{f.sub}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
