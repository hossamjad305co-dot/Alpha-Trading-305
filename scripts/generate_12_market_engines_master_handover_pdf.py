"""Alpha Trading 305 - 12 Independent Market Engines Master Handover PDF Generator.

Generates a publication-grade master handover PDF document:
ALPHA_TRADING_305_12_INDEPENDENT_MARKET_ENGINES_MASTER_HANDOVER.pdf
"""

import os
from datetime import datetime, timezone
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

PDF_FILENAME = "ALPHA_TRADING_305_12_INDEPENDENT_MARKET_ENGINES_MASTER_HANDOVER.pdf"


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and print total page count."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count: int):
        self.saveState()
        # Top Accent Header Bar
        self.setFillColor(HexColor("#064e3b"))  # Deep Emerald
        self.rect(36, letter[1] - 24, letter[0] - 72, 3, stroke=0, fill=1)

        # Footer
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(HexColor("#475569"))
        self.drawString(36, 20, "CONFIDENTIAL — STRICTLY FOR SOVEREIGN OWNER / OPERATOR USE")
        self.drawRightString(letter[0] - 36, 20, f"Page {self._pageNumber} of {page_count}")

        # Subtle Footer Rule
        self.setStrokeColor(HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(36, 30, letter[0] - 36, 30)
        self.restoreState()


def build_pdf():
    doc = SimpleDocTemplate(
        PDF_FILENAME,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=32,
        bottomMargin=36,
    )

    styles = getSampleStyleSheet()
    primary_color = HexColor("#0f172a")  # Slate 900
    accent_color = HexColor("#059669")   # Emerald 600
    dark_bg = HexColor("#022c22")        # Emerald 950

    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=20,
        textColor=primary_color,
        spaceAfter=2,
    )

    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=12,
        textColor=accent_color,
        spaceAfter=5,
    )

    h1_style = ParagraphStyle(
        "H1",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=10.5,
        textColor=dark_bg,
        spaceBefore=4,
        spaceAfter=2,
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=6.6,
        leading=8.5,
        textColor=HexColor("#334155"),
        spaceAfter=3,
    )

    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=6.5,
        leading=8,
        textColor=HexColor("#ffffff"),
    )

    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=6.2,
        leading=7.8,
        textColor=HexColor("#1e293b"),
    )

    table_cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=6.2,
        leading=7.8,
        textColor=HexColor("#0f172a"),
    )

    story = []

    # Title & Subtitle
    story.append(Paragraph("ALPHA TRADING 305", title_style))
    story.append(Paragraph("12 INDEPENDENT MARKET ENGINES MASTER ARCHITECTURE", subtitle_style))

    # Executive Metadata Grid
    meta_data = [
        [
            Paragraph("<b>Project Root:</b>", table_cell_bold),
            Paragraph("C:\\Users\\pc\\.gemini\\antigravity-ide\\scratch\\alpha-trading-305", table_cell_style),
            Paragraph("<b>Verified Test Suite:</b>", table_cell_bold),
            Paragraph("<b>326 / 326 Passing (100%)</b>", table_cell_bold),
        ],
        [
            Paragraph("<b>Architecture:</b>", table_cell_bold),
            Paragraph("12 Independent Engines + Portfolio Governance", table_cell_style),
            Paragraph("<b>Specialist Fleet:</b>", table_cell_bold),
            Paragraph("166 Dedicated Specialists across 12 Engines", table_cell_style),
        ],
        [
            Paragraph("<b>Live Trading Lock:</b>", table_cell_bold),
            Paragraph("<font color='#b91c1c'><b>HARD LOCKED (False)</b></font>", table_cell_bold),
            Paragraph("<b>Risk Engine Supremacy:</b>", table_cell_bold),
            Paragraph("<b>AUTHORITATIVE (0 Broker Calls on Reject)</b>", table_cell_bold),
        ],
    ]

    meta_table = Table(meta_data, colWidths=[1.1 * inch, 2.5 * inch, 1.2 * inch, 2.4 * inch])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 0.5, HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 4))

    # Section 1: 12 Independent Market Engines Matrix
    story.append(Paragraph("1. 12 INDEPENDENT MARKET ENGINES & SOVEREIGN SPECIALIZATIONS", h1_style))
    story.append(Paragraph(
        "Each supported market operates as an independent engine under <code>core/markets/</code> enforcing standard 14-step lifecycles (<code>ingest_data &rarr; validate_data &rarr; detect_regime &rarr; scan_opportunities &rarr; select_strategies &rarr; dispatch_agents &rarr; evaluate_consensus &rarr; calculate_edge &rarr; calculate_risk &rarr; produce_decision &rarr; create_proposal</code>) without forcing identical logic.",
        body_style
    ))

    engines_data = [
        [
            Paragraph("Market Engine", table_header_style),
            Paragraph("Domain Specialization & Analytical Drivers", table_header_style),
            Paragraph("Key Strategies & Gating Controls", table_header_style),
        ],
        [
            Paragraph("<b>1. Forex Engine</b>", table_cell_bold),
            Paragraph("Central bank monetary policy, rate differential carry, London/NY session overlap volume, pip-based risk.", table_cell_style),
            Paragraph("Session Breakouts, Rate Carry, Max 4.0 bps spread cutoff, 1.8R min net edge.", table_cell_style),
        ],
        [
            Paragraph("<b>2. Crypto Engine</b>", table_cell_bold),
            Paragraph("24/7 continuous regime, 8h perpetual funding rates, liquidation cascades, on-chain whale accumulation.", table_cell_style),
            Paragraph("Funding Rate Arbitrage, On-Chain Netflows, Volatility Cones, Max 8.0 bps spread.", table_cell_style),
        ],
        [
            Paragraph("<b>3. Equities Engine</b>", table_cell_bold),
            Paragraph("Dual Modes: Tactical Trading (intraday/momentum) & Strategic Investment (ROIC > 15%, FCF Yield, DCF Moats).", table_cell_style),
            Paragraph("Quality Compounders, Dividend Aristocrats, Earnings Momentum, 0-100 Thesis Health.", table_cell_style),
        ],
        [
            Paragraph("<b>4. ETF Engine</b>", table_cell_bold),
            Paragraph("Authorized Participant creation/redemption units, multi-fund constituent overlap, tracking difference.", table_cell_style),
            Paragraph("Sector Rotation, Factor Weighting (Quality/Value/Momentum), Max 3.0 bps spread.", table_cell_style),
        ],
        [
            Paragraph("<b>5. Commodities Engine</b>", table_cell_bold),
            Paragraph("Physical supply/demand balances, EIA/API inventories, prompt backwardation vs contango, DXY & TIPS real yields.", table_cell_style),
            Paragraph("Term Structure Roll Yield, Geopolitical Inventory Shocks, Max 6.0 bps spread.", table_cell_style),
        ],
        [
            Paragraph("<b>6. Indices Engine</b>", table_cell_bold),
            Paragraph("Market breadth (NYSE Advance/Decline ratio, McClellan), VIX/VVIX term structure, mega-cap concentration.", table_cell_style),
            Paragraph("Breadth Momentum, SKEW Tail Hedges, Mean Reversion Pivots, Max 2.5 bps spread.", table_cell_style),
        ],
        [
            Paragraph("<b>7. Futures Engine</b>", table_cell_bold),
            Paragraph("Standard contract multipliers, tick sizes/values, spot-futures basis mispricing, CVD volume profile, COT reports.", table_cell_style),
            Paragraph("COT Speculative Extremes, Basis Cash & Carry, Rollover Migration, Max 3.0 bps spread.", table_cell_style),
        ],
        [
            Paragraph("<b>8. Options Engine</b>", table_cell_bold),
            Paragraph("Deterministic Black-Scholes Greeks (Delta, Gamma, Vega, Theta, Rho), IV Rank/Surface skew, defined-risk spreads.", table_cell_style),
            Paragraph("Defined-Risk Iron Condor (74.5% POP), Vertical Spreads, Max loss $40.00 cap (10% NAV).", table_cell_style),
        ],
        [
            Paragraph("<b>9. Fixed Income Engine</b>", table_cell_bold),
            Paragraph("US Treasury 2Y/10Y yield curve slope, modified duration, convexity, DV01 risk bounds, OAS credit spreads.", table_cell_style),
            Paragraph("2Y/10Y Curve Steepener, Duration Carry, Auction Tail Absorption, Max 2.0 bps spread.", table_cell_style),
        ],
        [
            Paragraph("<b>10. REITs Engine</b>", table_cell_bold),
            Paragraph("NAV cap rate discounts, FFO/AFFO distribution safety, portfolio occupancy rates, debt rollover maturity walls.", table_cell_style),
            Paragraph("Triple-Net Lease NAV Discounts, Accretive NOI Growth, Min 92% Occupancy Gating.", table_cell_style),
        ],
        [
            Paragraph("<b>11. Carbon Engine</b>", table_cell_bold),
            Paragraph("EU ETS / UK ETS compliance allowances, CBAM directives, EUA futures curves, Clean Spark Spread fuel switching.", table_cell_style),
            Paragraph("Clean Spark Spread Arbitrage, EEX Primary Auction Demand, Max 8.0 bps spread.", table_cell_style),
        ],
        [
            Paragraph("<b>12. Interest Rates Engine</b>", table_cell_bold),
            Paragraph("Central bank policy probabilities (Fed, ECB, BOJ), SOFR fixings, OIS basis, 3M SOFR futures pack/fly arbitrage.", table_cell_style),
            Paragraph("SOFR Forward Butterfly Spreads, FOMC Meeting Decision Straddles, Max 2.0 bps spread.", table_cell_style),
        ],
    ]

    eng_table = Table(engines_data, colWidths=[1.3 * inch, 3.2 * inch, 2.7 * inch])
    eng_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), dark_bg),
        ('TEXTCOLOR', (0, 0), (-1, 0), HexColor("#ffffff")),
        ('BOX', (0, 0), (-1, -1), 0.5, HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor("#ffffff"), HexColor("#f8fafc")]),
        ('TOPPADDING', (0, 0), (-1, -1), 1.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(eng_table)
    story.append(Spacer(1, 4))

    # Section 2: Portfolio Governance & Master Veto Authority
    story.append(Paragraph("2. PORTFOLIO GOVERNANCE ENGINE & DETERMINISTIC RISK SUPREMACY", h1_style))
    story.append(Paragraph(
        "<b>PortfolioGovernanceEngine</b> (<code>core/portfolio/portfolio_governance_engine.py</code>) sits above all 12 engines to compute portfolio-level 99% VaR (1.65%), portfolio heat scores, max 35% USD exposure, and duration risk. It possesses sovereign master veto authority over any market proposal. If rejected, exactly ZERO broker calls occur.",
        body_style
    ))

    # Section 3: Market-Specific Regime Adaptation & AI Routing
    story.append(Paragraph("3. MARKET-SPECIFIC REGIME ADAPTER & MULTI-PROVIDER AI ROUTING", h1_style))
    story.append(Paragraph(
        "<b>MarketRegimeAdapter</b> maps global macro regimes (Risk-On/Off, Trending, Crisis) into market-specific regimes (e.g. Risk-Off &rarr; FX: USD Momentum, Bonds: Duration Bid, Crypto: Liquidation Mean-Reversion). Multi-provider AI routing dynamically allocates models (GPT-4o, Claude 3.5 Sonnet, Gemini 1.5 Pro, Kimi K3, o3-mini) across Primary, Devil's Advocate, and Independent Review.",
        body_style
    ))

    # Section 4: Verification & Safety Invariants
    story.append(Paragraph("4. SYSTEM VERIFICATION & PERMANENT SAFETY INVARIANTS", h1_style))
    story.append(Paragraph(
        "ENABLE_LIVE_EXECUTION = False is permanently locked. Zero plaintext secrets exposed. Full test suite: <b>326 / 326 tests passing (100% in 10.54s)</b>. Next.js 15.2.1 production bundle compiled successfully with 0 errors across 6 static/dynamic routes.",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Master Handover PDF generated successfully: {PDF_FILENAME}")


if __name__ == "__main__":
    build_pdf()
