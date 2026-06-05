"use client";

import type { ProductRoadmap } from "@/lib/types";

const PHASE_COLORS = ["#6366F1", "#A855F7", "#10B981", "#F59E0B"];

interface Props {
  roadmap: ProductRoadmap;
}

export function RoadmapTimeline({ roadmap }: Props) {
  if (!roadmap) return null;

  return (
    <div className="space-y-6">
      {/* MVP Features */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {[
          { label: "MVP Features", items: roadmap.mvp_features ?? [], color: "border-accent text-accent" },
          { label: "Phase 2 Features", items: roadmap.phase2_features ?? [], color: "border-purple-500 text-purple-400" },
          { label: "Phase 3 Features", items: roadmap.phase3_features ?? [], color: "border-green-500 text-green-400" },
        ].map(({ label, items, color }) => (
          <div key={label} className={`bg-bg-card border ${color.split(" ")[0]} rounded-xl p-5`}>
            <h3 className={`text-xs font-semibold ${color.split(" ")[1]} mb-3`}>{label}</h3>
            <ul className="space-y-2">
              {items.map((item, i) => (
                <li key={i} className="text-sm text-slate-300 flex gap-2">
                  <span className={`${color.split(" ")[1]} mt-0.5`}>◆</span>{item}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>

      {/* Timeline phases */}
      <div className="bg-bg-card border border-slate-700 rounded-2xl p-6">
        <h3 className="text-sm font-semibold text-white mb-6">12-Month Execution Roadmap</h3>
        <div className="space-y-6">
          {(roadmap.phases ?? []).map((phase, idx) => {
            const color = PHASE_COLORS[idx] ?? "#6366F1";
            return (
              <div key={idx} className="flex gap-4">
                <div className="flex flex-col items-center">
                  <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white flex-shrink-0" style={{ background: color }}>
                    {idx + 1}
                  </div>
                  {idx < (roadmap.phases ?? []).length - 1 && (
                    <div className="w-0.5 flex-1 mt-2" style={{ background: `${color}40` }} />
                  )}
                </div>
                <div className="flex-1 pb-4">
                  <div className="flex items-baseline gap-2 mb-2">
                    <h4 className="font-semibold text-white text-sm">{phase.phase}</h4>
                    <span className="text-xs px-2 py-0.5 rounded-full" style={{ background: `${color}20`, color }}>
                      Months {phase.months}
                    </span>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <p className="text-xs text-slate-500 mb-1.5">Milestones</p>
                      <ul className="space-y-1">
                        {(phase.milestones ?? []).map((m, i) => (
                          <li key={i} className="text-xs text-slate-300 flex gap-1.5">
                            <span style={{ color }}>→</span>{m}
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <p className="text-xs text-slate-500 mb-1.5">Hiring Needs</p>
                      <ul className="space-y-1">
                        {(phase.hiring_needs ?? []).map((h, i) => (
                          <li key={i} className="text-xs text-slate-300 flex gap-1.5">
                            <span className="text-slate-600">+</span>{h}
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
