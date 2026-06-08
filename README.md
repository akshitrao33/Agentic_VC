# Autonomous Startup Venture Studio (ASVS)

**A multi-agent AI boardroom that stress-tests your startup idea.**

Submit a business idea and 10 AI executives — CEO, CTO, CFO, CPO, CMO, VC Partner, Legal, Operations, Risk, and a Moderator — debate it across 4 structured rounds. They cross-examine each other, vote on whether to fund it, and produce a full investment package: scorecard, 5-year financial model, competitor analysis, risk matrix, and a downloadable VC-style investment memo PDF.

---

## What It Does

```
You submit a startup idea
        ↓
Round 1 — 9 agents independently analyse it (parallel)
        ↓
Round 2 — Cross-examination: CFO vs CMO, CTO vs Risk, VC vs Legal
        ↓
Round 3 — Each agent votes: FUND / REJECT / CONDITIONAL
        ↓
Round 4 — Moderator synthesises, scores 7 dimensions, writes summary
        ↓
Full report: scorecard · financial model · competitors · risks · roadmap · PDF memo
```

Everything streams live to the frontend via Server-Sent Events — you watch the debate happen in real time.

---

## Output

| Output | Details |
|---|---|
| Investment Decision | FUND / REJECT / CONDITIONAL with vote breakdown |
| Weighted Scorecard | 7 dimensions (Market, Product, Tech, Financial, Competitive, Execution, Team) |
| Financial Model | 5-year projections, burn rate, runway, LTV/CAC, break-even |
| Monte Carlo Simulation | 500 runs with variance on CAC, churn, market growth → P10/P50/P90 |
| Competitor Analysis | Landscape, SWOT, positioning |
| Risk Matrix | Probability × impact heatmap with mitigations |
| Product Roadmap | Phased milestone timeline |
| Investment Memo PDF | 8-section VC-style report, downloadable |
| Scenario Simulator | What-if: change marketing budget, pricing, team size, market conditions |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, FastAPI |
| Agent Orchestration | LangGraph (StateGraph, typed shared state) |
| LLM Abstraction | LangChain — swap providers via `.env` (Groq, OpenRouter, Gemini, Claude, GPT) |
| Database | SQLite + SQLAlchemy async (aiosqlite) |
| Vector Memory | ChromaDB |
| PDF Generation | ReportLab |
| Frontend | Next.js 15, TypeScript, Tailwind CSS, Recharts |
| Streaming | Server-Sent Events (SSE) |

---

## Architecture

```
frontend/                          backend/
├── app/                           ├── agents/           ← 10 LLM-backed agents
│   ├── page.tsx                   │   ├── base_agent.py
│   ├── session/[id]/              │   ├── ceo_agent.py
│   │   ├── page.tsx               │   ├── cto_agent.py
│   │   ├── report/                │   └── ...
│   │   └── scenario/              ├── core/
│   └── history/                   │   ├── graph.py      ← LangGraph 4-round debate
├── components/                    │   ├── state.py      ← BoardroomState TypedDict
│   ├── boardroom/                 │   ├── llm_config.py ← Provider factory
│   ├── charts/                    │   └── streaming.py  ← SSE queue per session
│   └── reports/                   ├── engines/
└── lib/                           │   ├── financial_engine.py
    ├── api.ts                     │   ├── investment_memo_generator.py
    ├── sse.ts                     │   ├── market_intelligence.py
    └── types.ts                   │   └── scenario_simulator.py
                                   ├── memory/
                                   │   ├── long_term.py  ← SQLite sessions
                                   │   └── semantic.py   ← ChromaDB embeddings
                                   └── api/routes/
                                       ├── analysis.py
                                       ├── reports.py
                                       ├── sessions.py
                                       └── scenarios.py
```

---

## The 10 Agents

| Agent | Role | Focus |
|---|---|---|
| CEO | Strategy | Vision, market fit, overall viability |
| CTO | Technical | Feasibility, scalability, architecture risk |
| CFO | Finance | Unit economics, burn rate, path to profitability |
| CPO | Product | Product-market fit, UX, feature prioritisation |
| CMO | Growth | Go-to-market, CAC, channels, brand |
| VC Partner | Investment | Return potential, moat, comparable exits |
| Legal | Compliance | Regulatory, IP, liability |
| Operations | Execution | Hiring, supply chain, processes |
| Risk | Downside | Black swans, stress tests, failure modes |
| Moderator | Synthesis | Weighted scoring, final decision |

The **Moderator's weighted score is computed in Python** — not by the LLM — to ensure consistency:

```
Market 20% · Product 20% · Technology 15% · Financial 15%
Competitive 10% · Execution 10% · Team 10%
```

---

## Getting Started

### Prerequisites
- Python 3.12+
- Node.js 20+
- An API key from any supported LLM provider (Groq free tier works)

### 1. Clone the repo
```bash
git clone https://github.com/akshitrao33/Agentic-VC.git
cd Agentic-VC
```

### 2. Configure environment
```bash
cp .env.example backend/.env
```

Open `backend/.env` and fill in your API key:
```bash
ACTIVE_PROVIDER=groq          # groq | openrouter | gemini | anthropic | openai
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

### 3. Start the backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 4. Start the frontend
```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

### Quick start (Windows)
```powershell
.\start.ps1
```

---

## Switching LLM Providers

Change one line in `backend/.env` — no code changes needed:

```bash
# Free options
ACTIVE_PROVIDER=groq
ACTIVE_PROVIDER=openrouter     # OPENROUTER_MODEL=openai/gpt-oss-120b:free

# Paid options
ACTIVE_PROVIDER=gemini
ACTIVE_PROVIDER=anthropic
ACTIVE_PROVIDER=openai
```

---

## How the Scoring Works

Raw dimension scores (0–10) come from the Moderator agent's structured JSON output. Python then applies fixed weights to produce the final 0–100 score. The LLM never outputs the final number directly — this prevents hallucinated or inconsistent scores.

---

## How Real-Time Streaming Works

Each analysis session gets its own `asyncio.Queue`. As each agent completes a round inside the LangGraph graph, it pushes an event to the queue. The `/api/stream/{session_id}` endpoint is a `StreamingResponse` that reads from this queue and formats output as SSE. The frontend uses `EventSource` to consume the stream and update the UI as each event arrives.

---

## Project Stats

- 10 AI agents with distinct personalities and system prompts
- 4 debate rounds, ~25 LLM calls per analysis
- 500 Monte Carlo simulation runs per financial model
- 7-dimension weighted scorecard
- 8-section investment memo PDF
- ~76 files, ~10,000 lines of code

---

## License

MIT
