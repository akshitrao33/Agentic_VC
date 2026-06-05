"""
VC-style Investment Memo generator — ReportLab PDF.
All table cells use Paragraph objects (required for word-wrap).
All Unicode box/arrow chars stripped to ASCII-safe equivalents.
"""

from __future__ import annotations
import asyncio
import logging
import re
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)
MEMO_OUTPUT_DIR = Path("./investment_memos")

# ── Colour palette (0-1 floats for ReportLab) ────────────────────────────────
_BLACK       = (0.08, 0.08, 0.08)
_WHITE       = (1.00, 1.00, 1.00)
_LIGHT_BG    = (0.96, 0.97, 0.98)
_RULE        = (0.80, 0.80, 0.80)
_MID         = (0.42, 0.42, 0.42)
_ACCENT      = (0.22, 0.30, 0.70)
_ACCENT_PALE = (0.91, 0.93, 0.98)
_GREEN_BG    = (0.90, 0.97, 0.92)
_RED_BG      = (0.98, 0.91, 0.91)
_AMBER_BG    = (0.99, 0.96, 0.88)
_FUND_G      = (0.05, 0.52, 0.28)
_FUND_R      = (0.78, 0.12, 0.12)
_FUND_A      = (0.80, 0.52, 0.04)


def _c(t):
    from reportlab.lib.colors import Color
    return Color(*t)


def _clean(text: str) -> str:
    """Replace Unicode chars Helvetica can't render with safe ASCII equivalents."""
    if not text:
        return ""
    # Common replacements
    replacements = {
        "•": "-",   # bullet •
        "‣": "-",   # triangular bullet
        "–": "-",   # en-dash
        "—": "-",   # em-dash
        "‘": "'",   # left single quote
        "’": "'",   # right single quote
        "“": '"',   # left double quote
        "”": '"',   # right double quote
        "‑": "-",   # non-breaking hyphen
        " ": " ",   # non-breaking space
        "→": "->",  # right arrow
        "■": "#",   # black square
        "□": ".",   # white square
        "█": "#",   # full block
        "▓": "#",   # dark shade
        "░": ".",   # light shade
        "×": "x",   # multiplication sign
        "·": ".",   # middle dot
        "…": "...", # ellipsis
    }
    for char, sub in replacements.items():
        text = text.replace(char, sub)
    # Strip any remaining non-latin-1 chars
    return text.encode("latin-1", errors="replace").decode("latin-1")


class InvestmentMemoGenerator:

    async def generate(self, report: dict) -> str:
        return await asyncio.to_thread(self._build, report)

    def _build(self, report: dict) -> str:
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                HRFlowable, PageBreak, KeepTogether,
            )
            from reportlab.lib.styles import ParagraphStyle
            from reportlab.lib.units import cm
            from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
        except ImportError:
            logger.error("reportlab not installed")
            return ""

        MEMO_OUTPUT_DIR.mkdir(exist_ok=True)

        sid       = report.get("session_id", "unknown")
        idea      = _clean(report.get("startup_idea", "Startup Idea"))
        decision  = report.get("investment_decision", "CONDITIONAL")
        sc        = report.get("scorecard", {})
        fm        = report.get("financial_model", {})
        comp      = report.get("competitor_analysis", {})
        roadmap   = report.get("roadmap", {})
        risks     = report.get("risk_matrix", {})
        agents    = report.get("agent_analyses", {})
        votes     = report.get("votes", {})
        vt        = report.get("vote_tally", {})
        summary   = _clean(report.get("executive_summary", ""))
        strengths = [_clean(s) for s in report.get("key_strengths", [])]
        concerns  = [_clean(c) for c in report.get("key_concerns", [])]
        nxt       = [_clean(s) for s in report.get("next_steps", [])]
        si        = report.get("structured_idea", {})
        date_str  = datetime.utcnow().strftime("%B %d, %Y")

        decision_color = _FUND_G if decision == "FUND" else _FUND_R if decision == "REJECT" else _FUND_A
        decision_bg    = _GREEN_BG if decision == "FUND" else _RED_BG if decision == "REJECT" else _AMBER_BG

        fname = f"investment_memo_{sid[:8]}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
        fpath = MEMO_OUTPUT_DIR / fname

        doc = SimpleDocTemplate(
            str(fpath), pagesize=A4,
            leftMargin=2.2*cm, rightMargin=2.2*cm,
            topMargin=2*cm, bottomMargin=2.2*cm,
        )
        W = A4[0] - 4.4*cm

        # ── Style helpers ─────────────────────────────────────────────────────
        def S(name, **kw):
            return ParagraphStyle(name, **kw)

        body   = S("body",   fontName="Helvetica",      fontSize=9,   leading=14, textColor=_c(_BLACK),  spaceAfter=4, alignment=TA_JUSTIFY)
        cell   = S("cell",   fontName="Helvetica",      fontSize=8.5, leading=12, textColor=_c(_BLACK))
        cell_b = S("cell_b", fontName="Helvetica-Bold", fontSize=8.5, leading=12, textColor=_c(_BLACK))
        # WHITE version — must be used for all Paragraphs inside dark header rows
        # (Paragraph textColor always overrides table TEXTCOLOR, so this is required)
        cell_hdr = S("cell_hdr", fontName="Helvetica-Bold", fontSize=8.5, leading=12, textColor=_c(_WHITE))
        lbl    = S("lbl",    fontName="Helvetica-Bold", fontSize=7.5, leading=11, textColor=_c(_MID))
        sec    = S("sec",    fontName="Helvetica-Bold", fontSize=10.5,leading=15, textColor=_c(_ACCENT), spaceBefore=10, spaceAfter=3)
        sub    = S("sub",    fontName="Helvetica-Bold", fontSize=8.5, leading=13, textColor=_c(_MID),    spaceBefore=8,  spaceAfter=3)
        bullet = S("bullet", fontName="Helvetica",      fontSize=9,   leading=13, textColor=_c(_BLACK),  leftIndent=10,  spaceAfter=3)
        ftr    = S("ftr",    fontName="Helvetica",      fontSize=7,   leading=10, textColor=_c(_MID))
        cover1 = S("cov1",   fontName="Helvetica-Bold", fontSize=26,  leading=32, textColor=_c(_BLACK))
        cover2 = S("cov2",   fontName="Helvetica",      fontSize=12,  leading=18, textColor=_c(_MID))
        dec_s  = S("dec",    fontName="Helvetica-Bold", fontSize=20,  leading=26, textColor=_c(decision_color))
        fund_s = S("fund",   fontName="Helvetica-Bold", fontSize=8,   leading=12, textColor=_c(_ACCENT))

        # shorthand constructors
        def P(text, style=body):
            return Paragraph(_clean(str(text or "-")), style)

        def SP(h=6):
            return Spacer(1, h)

        def HR():
            return HRFlowable(width="100%", thickness=0.4, color=_c(_RULE), spaceAfter=6, spaceBefore=2)

        def section_header(title):
            # KeepTogether ensures the header + rule never sit alone at page bottom
            return [KeepTogether([P(title, sec), HR()])]

        # ── Generic kv table (label | value) ─────────────────────────────────
        def kv(rows, widths=None):
            cw = widths or [W * 0.30, W * 0.70]
            data = [[P(k, lbl), P(v, cell)] for k, v in rows]
            t = Table(data, colWidths=cw)
            t.setStyle(TableStyle([
                ("VALIGN",         (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING",     (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING",  (0, 0), (-1, -1), 4),
                ("LEFTPADDING",    (0, 0), (-1, -1), 6),
                ("RIGHTPADDING",   (0, 0), (-1, -1), 6),
                ("ROWBACKGROUNDS", (0, 0), (-1, -1), [_c(_WHITE), _c(_LIGHT_BG)]),
                ("GRID",           (0, 0), (-1, -1), 0.3, _c(_RULE)),
            ]))
            return t

        # ── Score bar (coloured rectangle, no Unicode needed) ────────────────
        def score_bar(val: float, bar_col_width: float) -> "Table":
            """Returns a coloured progress bar as a nested Table flowable."""
            ratio      = max(0.0, min(1.0, val / 10.0))
            filled_w   = bar_col_width * ratio
            empty_w    = bar_col_width * (1 - ratio)
            bar_colour = _FUND_G if val >= 7 else _FUND_A if val >= 5 else _FUND_R
            if filled_w < 1:          # edge case: 0 score
                filled_w, empty_w = 0.5, bar_col_width - 0.5
            inner = Table([["", ""]], colWidths=[filled_w, empty_w], rowHeights=[8])
            inner.setStyle(TableStyle([
                ("BACKGROUND",    (0, 0), (0, 0), _c(bar_colour)),
                ("BACKGROUND",    (1, 0), (1, 0), _c(_LIGHT_BG)),
                ("TOPPADDING",    (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ("LEFTPADDING",   (0, 0), (-1, -1), 0),
                ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
                ("LINEABOVE",     (0, 0), (-1, 0), 0.5, _c(_RULE)),
                ("LINEBELOW",     (0, 0), (-1, 0), 0.5, _c(_RULE)),
                ("LINEBEFORE",    (0, 0), (0, 0),  0.5, _c(_RULE)),
                ("LINEAFTER",     (-1, 0),(-1, 0), 0.5, _c(_RULE)),
            ]))
            return inner

        # ── Styled header row table ───────────────────────────────────────────
        def header_table(headers, rows, col_widths):
            header_row = [P(h, cell_hdr) for h in headers]  # WHITE text on dark bg
            data_rows  = []
            for row in rows:
                data_rows.append([P(str(cell_val or "-"), cell) for cell_val in row])
            t = Table([header_row] + data_rows, colWidths=col_widths)
            t.setStyle(TableStyle([
                ("BACKGROUND",    (0, 0),  (-1, 0),  _c(_ACCENT)),
                ("TEXTCOLOR",     (0, 0),  (-1, 0),  _c(_WHITE)),
                ("FONTNAME",      (0, 0),  (-1, 0),  "Helvetica-Bold"),
                ("ROWBACKGROUNDS",(0, 1),  (-1, -1), [_c(_WHITE), _c(_LIGHT_BG)]),
                ("VALIGN",        (0, 0),  (-1, -1), "TOP"),
                ("TOPPADDING",    (0, 0),  (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0),  (-1, -1), 5),
                ("LEFTPADDING",   (0, 0),  (-1, -1), 6),
                ("RIGHTPADDING",  (0, 0),  (-1, -1), 6),
                ("GRID",          (0, 0),  (-1, -1), 0.3, _c(_RULE)),
            ]))
            return t

        story = []

        # ══════════════════════════════════════════════════════════════════════
        # COVER PAGE
        # ══════════════════════════════════════════════════════════════════════
        story += [
            SP(28),
            P("ASVS  |  AUTONOMOUS STARTUP VENTURE STUDIO", fund_s),
            SP(6),
            HRFlowable(width="100%", thickness=3, color=_c(_ACCENT), spaceAfter=18),
            P("INVESTMENT COMMITTEE MEMO", cover1),
            SP(6),
            P(idea[:150], cover2),
            SP(24),
            Table(
                [[P(f"RECOMMENDATION:  {decision}", dec_s)]],
                colWidths=[W],
                style=TableStyle([
                    ("BACKGROUND",    (0, 0), (-1, -1), _c(decision_bg)),
                    ("TOPPADDING",    (0, 0), (-1, -1), 14),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
                    ("LEFTPADDING",   (0, 0), (-1, -1), 16),
                    ("GRID",          (0, 0), (-1, -1), 0.5, _c(_RULE)),
                ]),
            ),
            SP(20),
            kv([
                ("Date",            date_str),
                ("Session ID",      sid[:20]),
                ("Overall Score",   f"{(sc.get('weighted_score') or 0):.0f} / 100"),
                ("Risk Level",      (sc.get('risk_level') or 'Medium').upper()),
                ("Vote Tally",      f"Fund: {vt.get('FUND',0)}   Reject: {vt.get('REJECT',0)}   Conditional: {vt.get('CONDITIONAL',0)}"),
                ("Industry",        _clean(si.get("industry") or si.get("market") or "-")),
                ("Stage",           (si.get("stage") or "idea").upper()),
            ], [W * 0.28, W * 0.72]),
            SP(24),
            HR(),
            SP(4),
            P("CONFIDENTIAL - For internal investment committee use only. Not for distribution. Generated by AI board simulation.", ftr),
            PageBreak(),
        ]

        # ══════════════════════════════════════════════════════════════════════
        # 1. EXECUTIVE SUMMARY
        # ══════════════════════════════════════════════════════════════════════
        story += section_header("1.  EXECUTIVE SUMMARY")
        story += [P(summary or "No executive summary generated."), SP(4)]

        story += [P("COMPANY OVERVIEW", sub)]
        story += [kv([
            ("Problem",         _clean(si.get("problem", "-"))),
            ("Solution",        _clean(si.get("solution", "-"))),
            ("Revenue Model",   _clean(si.get("revenue_model", "-"))),
            ("Target Customer", _clean(si.get("customer_segment", "-"))),
        ]), SP(4)]

        if strengths:
            story += [P("KEY STRENGTHS", sub)]
            for s in strengths:
                story.append(P(f"(+)  {s}", bullet))
            story.append(SP(4))

        if concerns:
            story += [P("KEY CONCERNS", sub)]
            for c in concerns:
                story.append(P(f"(-)  {c}", bullet))
            story.append(SP(4))

        # ══════════════════════════════════════════════════════════════════════
        # 2. INVESTMENT SCORECARD
        # ══════════════════════════════════════════════════════════════════════
        story += section_header("2.  INVESTMENT SCORECARD")

        dims = [
            ("Market Size",           "market_size",           "20%"),
            ("Product Viability",     "product_viability",     "20%"),
            ("Technical Feasibility", "tech_feasibility",      "15%"),
            ("Financial Strength",    "financial_strength",    "15%"),
            ("Competitive Advantage", "competitive_advantage", "10%"),
            ("Execution Risk",        "execution_risk",        "10%"),
            ("Team Assumptions",      "team_assumptions",      "10%"),
        ]

        BAR_COL_W  = W * 0.32          # outer column width
        BAR_INNER_W = BAR_COL_W - 14  # subtract cell padding (left=6 + right=8)

        # Build data rows: [dimension, weight, score_text, bar_flowable]
        sc_data_rows = []
        for label, key, wt in dims:
            val = float(sc.get(key) or 0)
            sc_data_rows.append([
                P(label, cell),
                P(wt, cell),
                P(f"{val:.1f} / 10", cell_b),
                score_bar(val, BAR_INNER_W),
            ])

        ws = float(sc.get("weighted_score") or 0)
        sc_data_rows.append([
            P("WEIGHTED TOTAL", cell_b),
            P("100%", cell_b),
            P(f"{ws:.1f} / 100", cell_b),
            score_bar(ws / 10, BAR_INNER_W),  # scale 0-100 back to 0-10 for bar
        ])

        sc_table = Table(
            # Header row uses cell_hdr (white text) — NOT cell_b (black text)
            [[P(h, cell_hdr) for h in ["Dimension", "Weight", "Score", "Score Bar"]]]
            + sc_data_rows,
            colWidths=[W * 0.36, W * 0.09, W * 0.18, BAR_COL_W],
            rowHeights=[None] * (len(sc_data_rows) + 1),
        )
        sc_table.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0),  (-1, 0),   _c(_ACCENT)),     # header bg
            ("BACKGROUND",    (0, -1), (-1, -1),  _c(_ACCENT_PALE)), # totals row
            ("ROWBACKGROUNDS",(0, 1),  (-1, -2),  [_c(_WHITE), _c(_LIGHT_BG)]),
            ("VALIGN",        (0, 0),  (-1, -1),  "MIDDLE"),
            ("TOPPADDING",    (0, 0),  (-1, 0),   6),
            ("BOTTOMPADDING", (0, 0),  (-1, 0),   6),
            ("TOPPADDING",    (0, 1),  (-1, -1),  7),
            ("BOTTOMPADDING", (0, 1),  (-1, -1),  7),
            ("LEFTPADDING",   (0, 0),  (-1, -1),  6),
            ("RIGHTPADDING",  (0, 0),  (-1, -1),  6),
            ("RIGHTPADDING",  (3, 0),  (3, -1),   8),   # extra padding right of bar
            ("GRID",          (0, 0),  (-1, -1),  0.3, _c(_RULE)),
        ]))
        story += [sc_table, SP(4)]

        # ══════════════════════════════════════════════════════════════════════
        # 3. FINANCIAL ANALYSIS
        # ══════════════════════════════════════════════════════════════════════
        story += section_header("3.  FINANCIAL ANALYSIS")

        if fm:
            story += [kv([
                ("Monthly Burn Rate",  f"${fm.get('burn_rate_monthly', 0):,.0f}"),
                ("Runway",             f"{fm.get('runway_months', 0):.1f} months"),
                ("Customer Acq. Cost", f"${fm.get('cac', 0):,.0f}"),
                ("Lifetime Value",     f"${fm.get('ltv', 0):,.0f}"),
                ("LTV : CAC Ratio",    f"{fm.get('ltv_cac_ratio', 0):.1f}x"),
                ("Gross Margin",       f"{fm.get('gross_margin_pct', 0):.0f}%"),
                ("Break-Even Month",   f"Month {fm.get('break_even_month', 'TBD')}"),
            ]), SP(4)]

            projs = fm.get("revenue_projections", [])
            if projs:
                story += [P("REVENUE PROJECTIONS", sub)]
                story += [header_table(
                    ["Year", "Annual Revenue", "Customers", "MRR"],
                    [[f"Year {p['year']}", f"${p['revenue']:,.0f}", f"{p['customers']:,}", f"${p['mrr']:,.0f}"] for p in projs[:5]],
                    [W * 0.15, W * 0.30, W * 0.25, W * 0.30],
                ), SP(4)]

            base = fm.get("base_case_revenue_y3", 0)
            if base:
                story += [
                    P("YEAR-3 SCENARIO ANALYSIS", sub),
                    kv([
                        ("Best Case",         f"${fm.get('best_case_revenue_y3', 0):,.0f}"),
                        ("Base Case",         f"${base:,.0f}"),
                        ("Worst Case",        f"${fm.get('worst_case_revenue_y3', 0):,.0f}"),
                        ("Monte Carlo Median",f"${fm.get('monte_carlo_median', 0):,.0f}" if fm.get("monte_carlo_median") else "-"),
                    ]),
                    SP(4),
                ]

        # ══════════════════════════════════════════════════════════════════════
        # 4. MARKET & COMPETITIVE ANALYSIS
        # ══════════════════════════════════════════════════════════════════════
        story += section_header("4.  MARKET & COMPETITIVE ANALYSIS")

        story += [kv([
            ("TAM Estimate",   _clean(comp.get("tam_estimate", "-"))),
            ("Market Gap",     _clean(comp.get("market_gap", "-"))),
            ("Positioning",    _clean(comp.get("positioning_recommendation", "-"))),
        ]), SP(5)]

        competitors = comp.get("competitors", [])
        if competitors:
            story += [P("COMPETITIVE LANDSCAPE", sub)]
            comp_rows = []
            for c in competitors[:5]:
                strengths_txt = "; ".join(c.get("strengths", [])[:3])
                weakness_txt  = "; ".join(c.get("weaknesses", [])[:3])
                funding_txt   = _clean(c.get("funding") or "-")
                comp_rows.append([
                    _clean(c.get("name", "-")),
                    _clean((c.get("description") or "-")[:120]),
                    _clean(strengths_txt[:100]),
                    _clean(weakness_txt[:100]),
                ])
            story += [
                header_table(
                    ["Company", "Description", "Strengths", "Weaknesses"],
                    comp_rows,
                    [W * 0.16, W * 0.32, W * 0.26, W * 0.26],
                ),
                SP(5),
            ]

        swot = comp.get("swot", {})
        if swot:
            story += [P("SWOT ANALYSIS", sub)]

            def swot_cell(items, prefix):
                text = "<br/>".join(
                    f"{prefix}  {_clean(str(i))}"
                    for i in (items or [])[:5]
                )
                return Paragraph(text or "-", cell)

            swot_data = [
                # Header rows use cell_hdr (white text) — backgrounds are dark
                [P("STRENGTHS", cell_hdr),                    P("WEAKNESSES", cell_hdr)],
                [swot_cell(swot.get("strengths", []), "(+)"),  swot_cell(swot.get("weaknesses", []), "(-)") ],
                [P("OPPORTUNITIES", cell_hdr),                 P("THREATS", cell_hdr)],
                [swot_cell(swot.get("opportunities", []), "(+)"), swot_cell(swot.get("threats", []), "(!)")],
            ]
            swot_table = Table(swot_data, colWidths=[W * 0.50, W * 0.50])
            swot_table.setStyle(TableStyle([
                ("BACKGROUND",    (0, 0), (-1, 0), _c(_ACCENT)),
                ("BACKGROUND",    (0, 2), (-1, 2), _c((0.20, 0.20, 0.20))),
                ("TEXTCOLOR",     (0, 0), (-1, 0), _c(_WHITE)),
                ("TEXTCOLOR",     (0, 2), (-1, 2), _c(_WHITE)),
                ("VALIGN",        (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING",    (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING",   (0, 0), (-1, -1), 8),
                ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
                ("GRID",          (0, 0), (-1, -1), 0.4, _c(_RULE)),
            ]))
            story += [swot_table, SP(4)]

        # ══════════════════════════════════════════════════════════════════════
        # 5. RISK ASSESSMENT
        # ══════════════════════════════════════════════════════════════════════
        story += section_header("5.  RISK ASSESSMENT")

        risk_list = risks.get("risks", [])
        if risk_list:
            risk_rows = []
            for r in risk_list[:8]:
                impact = (r.get("impact") or "-").upper()
                prob   = (r.get("probability") or "-").upper()
                mit    = _clean(r.get("mitigation") or "-")
                name   = _clean(r.get("risk_name") or "-")
                risk_rows.append([name, prob, impact, mit])

            story += [
                header_table(
                    ["Risk", "Probability", "Impact", "Mitigation"],
                    risk_rows,
                    [W * 0.22, W * 0.12, W * 0.10, W * 0.56],
                ),
                SP(4),
            ]
        else:
            story += [P("No risk data available."), SP(3)]

        # ══════════════════════════════════════════════════════════════════════
        # 6. BOARD ANALYSIS & VOTING RECORD
        # ══════════════════════════════════════════════════════════════════════
        story += section_header("6.  BOARD ANALYSIS & VOTING RECORD")

        agent_rows = []
        for agent_name, data in agents.items():
            r1        = (data or {}).get("round1", {})
            vote_data = (votes or {}).get(agent_name, {})
            summary_t = _clean((r1.get("summary") or "")[:120])
            agent_rows.append([
                _clean(agent_name),
                (r1.get("stance") or "-").capitalize(),
                vote_data.get("vote") or "-",
                f"{vote_data.get('confidence', 0)}%",
                summary_t,
            ])

        story += [
            header_table(
                ["Agent", "Stance", "Vote", "Conf.", "Analysis Summary"],
                agent_rows,
                [W * 0.10, W * 0.09, W * 0.10, W * 0.07, W * 0.64],
            ),
            SP(4),
        ]

        # ══════════════════════════════════════════════════════════════════════
        # 7. PRODUCT ROADMAP
        # ══════════════════════════════════════════════════════════════════════
        story += section_header("7.  PRODUCT & EXECUTION ROADMAP")

        mvp = roadmap.get("mvp_features", [])
        if mvp:
            story += [P("MVP FEATURES", sub)]
            for f in mvp[:6]:
                story.append(P(f"(+)  {_clean(f)}", bullet))
            story.append(SP(3))

        for phase in (roadmap.get("phases") or []):
            miles = "  /  ".join(_clean(m) for m in phase.get("milestones", [])[:3])
            hires = "  /  ".join(_clean(h) for h in phase.get("hiring_needs", [])[:3])
            story += [
                P(f"{_clean(phase.get('phase','Phase'))}  -  Months {phase.get('months','')}", sub),
                kv([
                    ("Milestones", miles or "-"),
                    ("Hiring",     hires or "-"),
                ]),
                SP(4),
            ]

        # ══════════════════════════════════════════════════════════════════════
        # 8. RECOMMENDATION & NEXT STEPS
        # ══════════════════════════════════════════════════════════════════════
        story += section_header("8.  RECOMMENDATION & NEXT STEPS")

        conditions = _clean(sc.get("conditions") or "")
        story += [
            kv([
                ("Final Decision", decision),
                ("Score",          f"{(sc.get('weighted_score') or 0):.1f} / 100"),
                ("Risk Level",     (sc.get('risk_level') or 'Medium').upper()),
                ("Conditions",     conditions or ("None" if decision == "FUND" else "See concerns above")),
            ]),
            SP(4),
        ]

        if nxt:
            story += [P("IMMEDIATE NEXT STEPS", sub)]
            for i, step in enumerate(nxt[:6], 1):
                story.append(P(f"{i}.  {_clean(step)}", bullet))
            story.append(SP(3))

        # Footer
        story += [
            SP(10),
            HR(),
            SP(4),
            P(f"ASVS Investment Memo  |  Session {sid[:16]}  |  Generated {date_str}  |  AI-generated analysis for educational purposes.", ftr),
        ]

        doc.build(story)
        logger.info(f"Memo saved: {fpath}")
        return str(fpath)
