import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ASVS — Autonomous Startup Venture Studio",
  description: "AI-powered boardroom: 10 executive agents debate your startup idea and produce VC-grade output.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-bg-dark text-slate-100 antialiased">

        {/* ── Navbar ──────────────────────────────────────────── */}
        <header className="fixed top-0 inset-x-0 z-50 border-b border-white/5 glass">
          <div className="max-w-screen-xl mx-auto px-6 h-14 flex items-center justify-between">

            {/* Brand */}
            <a href="/" className="flex items-center gap-2.5 group">
              <div className="w-7 h-7 rounded-lg bg-accent/20 border border-accent/30 flex items-center justify-center text-accent font-bold text-sm group-hover:bg-accent/30 transition-colors">
                A
              </div>
              <span className="font-bold text-white tracking-tight">ASVS</span>
              <span className="hidden sm:block text-xs text-slate-500 font-normal border-l border-slate-700 pl-2.5">
                Autonomous Startup Venture Studio
              </span>
            </a>

            {/* Nav links */}
            <nav className="flex items-center gap-1">
              <a href="/" className="px-3 py-1.5 rounded-lg text-sm text-slate-400 hover:text-white hover:bg-white/5 transition-all">
                New Analysis
              </a>
              <a href="/history" className="px-3 py-1.5 rounded-lg text-sm text-slate-400 hover:text-white hover:bg-white/5 transition-all">
                History
              </a>
              <a
                href="http://localhost:8000/docs"
                target="_blank"
                rel="noreferrer"
                className="px-3 py-1.5 rounded-lg text-sm text-slate-500 hover:text-slate-300 hover:bg-white/5 transition-all"
              >
                API ↗
              </a>
            </nav>
          </div>
        </header>

        {/* ── Page content (offset navbar height) ─────────────── */}
        <main className="pt-14 min-h-screen">
          {children}
        </main>

      </body>
    </html>
  );
}
