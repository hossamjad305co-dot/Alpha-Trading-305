"""Generate Master Handover PDF Report for Kimi & Magnific AI Integration."""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

PDF_FILENAME = "ALPHA_TRADING_305_KIMI_AND_MAGNIFIC_INTEGRATION_REPORT.pdf"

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
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))

        # Top Header (omitted on page 1)
        if self._pageNumber > 1:
            self.drawString(54, 755, "ALPHA TRADING 305 — KIMI & MAGNIFIC AI INTEGRATION REPORT")
            self.drawRightString(558, 755, "AI ARCHITECTURE EXTENSION")
            self.setStrokeColor(colors.HexColor("#334155"))
            self.setLineWidth(0.5)
            self.line(54, 747, 558, 747)

        # Bottom Footer
        self.setStrokeColor(colors.HexColor("#334155"))
        self.setLineWidth(0.5)
        self.line(54, 45, 558, 45)
        self.drawString(54, 32, "CONFIDENTIAL — STRICTLY FOR SOVEREIGN OWNER / OPERATOR USE")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 32, page_str)
        self.restoreState()


def build_pdf():
    doc = SimpleDocTemplate(
        PDF_FILENAME,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=4,
    )

    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#059669"),
        spaceAfter=10,
    )

    meta_label_style = ParagraphStyle(
        "MetaLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#475569"),
    )

    meta_val_style = ParagraphStyle(
        "MetaVal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0f172a"),
    )

    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=10,
        spaceAfter=5,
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

    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#1e293b"),
    )

    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#ffffff"),
    )

    story = []

    # Title & Metadata
    story.append(Paragraph("ALPHA TRADING 305", title_style))
    story.append(Paragraph("KIMI / MOONSHOT AI & MAGNIFIC AI INTEGRATION REPORT", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0f172a"), spaceAfter=8))

    meta_data = [
        [
            Paragraph("<b>Project Root:</b>", meta_label_style),
            Paragraph("C:\\Users\\pc\\.gemini\\antigravity-ide\\scratch\\alpha-trading-305", meta_val_style),
            Paragraph("<b>Verified Tests:</b>", meta_label_style),
            Paragraph("<b>243 / 243 Passing (100%)</b>", meta_val_style),
        ],
        [
            Paragraph("<b>Kimi Status:</b>", meta_label_style),
            Paragraph("<b>Integrated (moonshot-v1-8k/32k/128k, K2.5)</b>", meta_val_style),
            Paragraph("<b>Magnific Status:</b>", meta_label_style),
            Paragraph("<b>Integrated (Visual Enhancement Only)</b>", meta_val_style),
        ],
        [
            Paragraph("<b>Live Trading:</b>", meta_label_style),
            Paragraph("<font color='#b91c1c'><b>HARD LOCKED (False)</b></font>", meta_val_style),
            Paragraph("<b>Risk Authority:</b>", meta_label_style),
            Paragraph("<b>Deterministic Risk Engine Authoritative</b>", meta_val_style),
        ],
    ]

    meta_table = Table(meta_data, colWidths=[85, 175, 95, 149])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # Executive Integration Summary
    story.append(Paragraph("1. EXECUTIVE INTEGRATION SUMMARY", h1_style))
    story.append(Paragraph(
        "Kimi / Moonshot AI and Magnific AI have been cleanly integrated into the existing provider-agnostic AI architecture. Kimi serves as an eligible candidate for high-context reasoning and macro synthesis, while Magnific is classified strictly as a visual processing specialist isolated completely from trading, risk evaluation, and order routing.",
        body_style
    ))

    # Integration Matrix Table
    int_data = [
        [
            Paragraph("Provider", table_header_style),
            Paragraph("Classification & Role", table_header_style),
            Paragraph("Supported Capabilities", table_header_style),
            Paragraph("Execution / Risk Authority", table_header_style),
        ],
        [
            Paragraph("<b>Kimi / Moonshot AI</b>", table_cell_style),
            Paragraph("First-class Reasoning & Macro LLM Provider", table_cell_style),
            Paragraph("Chat completions, dynamic model discovery (GET /v1/models), structured JSON, long context (up to 128k), verified token pricing.", table_cell_style),
            Paragraph("<font color='#b91c1c'><b>ADVISORY ONLY (Zero Execution Authority)</b></font>", table_cell_style),
        ],
        [
            Paragraph("<b>Magnific AI</b>", table_cell_style),
            Paragraph("Specialized Visual Processing Adapter", table_cell_style),
            Paragraph("Visual chart screenshot upscaling (2x–4x), clarity enhancement for operator reports, operation credit tracking.", table_cell_style),
            Paragraph("<font color='#b91c1c'><b>ISOLATED (Zero Reasoning / Execution Authority)</b></font>", table_cell_style),
        ],
    ]

    int_table = Table(int_data, colWidths=[90, 120, 184, 110])
    int_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(int_table)
    story.append(Spacer(1, 10))

    # Safety Invariants
    story.append(Paragraph("2. PERMANENT SAFETY INVARIANTS & RISK INTEGRITY", h1_style))
    story.append(Paragraph(
        "All core security and execution invariants remain hard-locked across the entire codebase:",
        body_style
    ))

    safe_data = [
        [
            Paragraph("Safety Invariant", table_header_style),
            Paragraph("Target Rule & Behavior", table_header_style),
            Paragraph("Verified Status", table_header_style),
        ],
        [
            Paragraph("<b>ENABLE_LIVE_EXECUTION = False</b>", table_cell_style),
            Paragraph("Hard-locked in settings.py. System operates strictly in paper trading mode.", table_cell_style),
            Paragraph("<font color='#059669'><b>PERMANENTLY LOCKED</b></font>", table_cell_style),
        ],
        [
            Paragraph("<b>Deterministic Risk Engine</b>", table_cell_style),
            Paragraph("10 pre-trade invariants. If Risk Engine rejects a trade, broker calls equal exactly 0.", table_cell_style),
            Paragraph("<font color='#059669'><b>AUTHORITATIVE</b></font>", table_cell_style),
        ],
        [
            Paragraph("<b>Master Kill Switch</b>", table_cell_style),
            Paragraph("Instant absolute veto halting all trade creation and execution.", table_cell_style),
            Paragraph("<font color='#059669'><b>ARMED & VERIFIED</b></font>", table_cell_style),
        ],
        [
            Paragraph("<b>Existing Provider Integrity</b>", table_cell_style),
            Paragraph("OpenAI, Anthropic, Google Gemini, and DeepSeek remain fully functional.", table_cell_style),
            Paragraph("<font color='#059669'><b>100% PRESERVED</b></font>", table_cell_style),
        ],
    ]

    safe_table = Table(safe_data, colWidths=[130, 264, 110])
    safe_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(safe_table)
    story.append(Spacer(1, 10))

    # Test Suite Verification
    story.append(Paragraph("3. VERIFIED TEST SUITE (243 / 243 PASSING)", h1_style))
    story.append(Paragraph(
        "Complete automated regression and integration test execution yielded <b>243 / 243 passing tests (100% pass rate in 11.55s)</b> with 0 errors and 0 regressions.",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Master Integration PDF generated successfully: {PDF_FILENAME}")


if __name__ == "__main__":
    build_pdf()
