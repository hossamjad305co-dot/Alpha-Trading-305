"""Alpha Trading 305 - Master Forensic Audit PDF Generator."""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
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

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#0f172a"))

        # Running Header
        self.drawString(54, 750, "ALPHA TRADING 305")
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        self.drawString(145, 750, "// MASTER FORENSIC AUDIT REPORT (UI / AI / CLOUD)")

        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(54, 742, 558, 742)

        # Running Footer
        self.line(54, 45, 558, 45)
        self.drawString(54, 32, "STRICTLY CONFIDENTIAL — READ-ONLY MASTER FORENSIC AUDIT")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 32, page_str)
        self.restoreState()


def build_pdf():
    pdf_path = "ALPHA_TRADING_305_MASTER_UI_AI_DEPLOYMENT_FORENSIC_AUDIT.pdf"
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#475569"),
        spaceAfter=15,
    )
    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6,
    )
    cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#1e293b"),
    )
    cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#0f172a"),
    )

    story = []

    # Title Block
    story.append(Paragraph("ALPHA TRADING 305", title_style))
    story.append(Paragraph("MASTER FORENSIC AUDIT — UI / ARABIC / AI MODELS / VERCEL DEPLOYMENT", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=10))

    # Executive Summary
    story.append(Paragraph("1. Executive Summary & Root-Cause Verdict", h1_style))
    exec_summary_text = (
        "<b>Core Finding:</b> The Owner's observation that the dashboard appears unfinished, relies on old AI models, "
        "and is disconnected from live data is <b>100% technically validated</b>. The issues stem from four critical root causes: "
        "<br/>1. <b>Uncommitted Git State:</b> Remote GitHub (develop/main) is frozen at commit 03502b6, leaving modern implementations local."
        "<br/>2. <b>Hardcoded Localhost APIs:</b> control-center/page.tsx calls http://localhost:8000 directly, failing on Vercel."
        "<br/>3. <b>Static Frontend AI Mock:</b> model-routing.tsx renders hardcoded lists rather than dynamic backend telemetry."
        "<br/>4. <b>Unconfigured Public API URL:</b> FastAPI runs locally on port 8000 without a public HTTPS deployment URL."
    )
    story.append(Paragraph(exec_summary_text, body_style))

    # Project Inventory Table
    story.append(Paragraph("2. Project Inventory & Monorepo State", h1_style))
    inv_data = [
        [Paragraph("Path / Component", cell_bold), Paragraph("Purpose", cell_bold), Paragraph("State", cell_bold), Paragraph("Risk Level", cell_bold)],
        [Paragraph("alpha-trading-305 (Root)", cell_style), Paragraph("Active Monorepo Source Code (Core, Backend, Dashboard)", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Critical Source", cell_style)],
        [Paragraph("C:\\وكيل تداول", cell_style), Paragraph("Export Directory for Historical PDFs & Word Docs", cell_style), Paragraph("ARCHIVE / DOCS", cell_style), Paragraph("None (Docs only)", cell_style)],
        [Paragraph("apps/dashboard", cell_style), Paragraph("Next.js 15.2.1 Frontend Terminal", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Vercel Target", cell_style)],
        [Paragraph("apps/api", cell_style), Paragraph("FastAPI Institutional REST Gateway", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Backend Engine", cell_style)],
        [Paragraph("core / ai", cell_style), Paragraph("Quant Engine, Risk Engine, Sizers, Models, MCP", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Execution Core", cell_style)],
    ]
    t_inv = Table(inv_data, colWidths=[120, 200, 90, 94])
    t_inv.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_inv)
    story.append(Spacer(1, 10))

    # AI Model Stack Table
    story.append(Paragraph("3. AI Model Stack & Routing Reality Matrix", h1_style))
    model_data = [
        [Paragraph("Provider", cell_bold), Paragraph("Model ID", cell_bold), Paragraph("Tier", cell_bold), Paragraph("Registry Status", cell_bold), Paragraph("Actual Reality", cell_bold)],
        [Paragraph("OpenAI", cell_style), Paragraph("gpt-5.6 / sol / terra", cell_style), Paragraph("L3", cell_style), Paragraph("Requested / Persona", cell_style), Paragraph("Placeholder (Mocks)", cell_style)],
        [Paragraph("OpenAI", cell_style), Paragraph("gpt-4o / o3-mini / o1", cell_style), Paragraph("L2/L3", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Verified (Keys needed)", cell_style)],
        [Paragraph("Anthropic", cell_style), Paragraph("claude-3-7-sonnet-20250219", cell_style), Paragraph("L3", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Verified (Supervisor)", cell_style)],
        [Paragraph("Anthropic", cell_style), Paragraph("claude-3-5-sonnet / haiku", cell_style), Paragraph("L1/L2", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Verified (Market/Risk)", cell_style)],
        [Paragraph("Google", cell_style), Paragraph("gemini-2.0-flash / 1.5-pro", cell_style), Paragraph("L1/L2", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Verified (Free Tier)", cell_style)],
        [Paragraph("DeepSeek", cell_style), Paragraph("deepseek-chat / reasoner", cell_style), Paragraph("L2/L3", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Verified (V3 / R1)", cell_style)],
        [Paragraph("Kimi / Moonshot", cell_style), Paragraph("moonshot-v1 / kimi-k2.5", cell_style), Paragraph("L1-L3", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Verified (Long Context)", cell_style)],
        [Paragraph("Magnific AI", cell_style), Paragraph("magnific-upscale-v1", cell_style), Paragraph("VISUAL", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Visual Chart Super-Res", cell_style)],
        [Paragraph("Safety Baseline", cell_style), Paragraph("mock-safety-engine", cell_style), Paragraph("L0", cell_style), Paragraph("ACTIVE", cell_bold), Paragraph("Pure Quant / $0.00 Spend", cell_style)],
    ]
    t_mod = Table(model_data, colWidths=[80, 130, 45, 110, 139])
    t_mod.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_mod)
    story.append(Spacer(1, 10))

    # Production Gap Table
    story.append(Paragraph("4. Production Gap & Root Cause Classification", h1_style))
    gap_data = [
        [Paragraph("Defect Area", cell_bold), Paragraph("Current State", cell_bold), Paragraph("Target State", cell_bold), Paragraph("Severity", cell_bold)],
        [Paragraph("GitHub Sync", cell_style), Paragraph("Remote at 03502b6 (stale)", cell_style), Paragraph("develop pushed with all latest code", cell_style), Paragraph("P0 (Blocker)", cell_bold)],
        [Paragraph("API Endpoint", cell_style), Paragraph("Hardcoded localhost:8000", cell_style), Paragraph("apiUrl() with NEXT_PUBLIC_API_URL", cell_style), Paragraph("P0 (Blocker)", cell_bold)],
        [Paragraph("Backend Host", cell_style), Paragraph("Running local only", cell_style), Paragraph("Deployed on VPS / Cloud HTTPS", cell_style), Paragraph("P0 (Blocker)", cell_bold)],
        [Paragraph("AI Telemetry", cell_style), Paragraph("Static hardcoded cards", cell_style), Paragraph("Live fetch from /api/v1/control-center/models", cell_style), Paragraph("P1 (Critical)", cell_bold)],
        [Paragraph("Arabic i18n", cell_style), Paragraph("Core tabs translated; sub-tabs English", cell_style), Paragraph("100% dictionary coverage via useI18n()", cell_style), Paragraph("P2 (High)", cell_style)],
    ]
    t_gap = Table(gap_data, colWidths=[90, 140, 180, 94])
    t_gap.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_gap)
    story.append(Spacer(1, 10))

    # Mandatory Action Plan
    story.append(Paragraph("5. Step-by-Step Implementation Remediation Plan", h1_style))
    plan_text = (
        "<b>Phase 1:</b> Commit and push all verified local workspace code to origin/develop and origin/main.<br/>"
        "<b>Phase 2:</b> Refactor all frontend fetch calls in control-center/page.tsx to use apiUrl().<br/>"
        "<b>Phase 3:</b> Connect AI Model Routing and Operations components to dynamic backend telemetry.<br/>"
        "<b>Phase 4:</b> Complete remaining Arabic translations in sub-panels while keeping financial acronyms standard.<br/>"
        "<b>Phase 5:</b> Configure Vercel Production Environment Variables (NEXT_PUBLIC_API_URL, NEXT_PUBLIC_SUPABASE_URL)."
    )
    story.append(Paragraph(plan_text, body_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {pdf_path}")


if __name__ == "__main__":
    build_pdf()
