"""Alpha Trading 305 - Phase 2 Completion Report PDF Generator."""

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
        self.drawString(145, 750, "// PHASE 2 PRODUCTION CONTROL CENTER COMPLETION REPORT")

        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(54, 742, 558, 742)

        # Running Footer
        self.line(54, 45, 558, 45)
        self.drawString(54, 32, "CONFIDENTIAL — VERIFIED PHASE 2 PRODUCTION COMPLETION")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 32, page_str)
        self.restoreState()


def build_pdf():
    pdf_path = "ALPHA_TRADING_305_PHASE_2_PRODUCTION_CONTROL_CENTER_COMPLETION_REPORT.pdf"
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
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#475569"),
        spaceAfter=12,
    )
    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=11.5,
        textColor=colors.HexColor("#334155"),
        spaceAfter=5,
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

    # Header
    story.append(Paragraph("ALPHA TRADING 305", title_style))
    story.append(Paragraph("PHASE 2: PRODUCTION OWNER CONTROL CENTER, SECURITY & SETTINGS COMPLETION REPORT", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=8))

    # Executive Overview
    story.append(Paragraph("1. Phase 2 Executive Completion Overview", h1_style))
    exec_text = (
        "Phase 2 has successfully rebuilt and wired the full user-facing terminal experience into an institutional "
        "Owner Control Center. Every sensitive capability is now connected end-to-end (UI -> API -> Service -> Vault -> Audit -> UI). "
        "<b>Zero localhost calls</b> remain in production, <b>369/369 tests</b> are passing, Next.js 15.2.1 compiled cleanly across all routes, "
        "and both develop/main branches are synchronized to GitHub (commit 7991886)."
    )
    story.append(Paragraph(exec_text, body_style))

    # Feature Matrix Table
    story.append(Paragraph("2. Implemented Production Capabilities Matrix", h1_style))
    matrix_data = [
        [Paragraph("Module / Component", cell_bold), Paragraph("Delivered Capability", cell_bold), Paragraph("Security & Protocol", cell_bold), Paragraph("Status", cell_bold)],
        [Paragraph("Security Center", cell_style), Paragraph("4-Tier Modes (A: 1PW+1OTP, B: 2PW+1OTP, C: 1PW+2OTP, D: 2PW+2OTP)", cell_style), Paragraph("Step-Up MFA Required", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("Password Security", cell_style), Paragraph("Primary & Independent Secondary Password with strength meter", cell_style), Paragraph("Salted bcrypt / Vault", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("Multi-Channel MFA", cell_style), Paragraph("TOTP (QR setup), SMS, WhatsApp, Email, Passkey/WebAuthn", cell_style), Paragraph("RFC 6238 / FIDO2", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("Recovery Vault", cell_style), Paragraph("8 single-use emergency recovery codes with usage tracking", cell_style), Paragraph("AES-256-GCM Encrypted", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("Capital Management", cell_style), Paragraph("Multi-bucket allocation sliders (Trading, Invest, Cash, Buffer <= 100%)", cell_style), Paragraph("Delta visualizer + MFA", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("AI Capital Advisor", cell_style), Paragraph("Macro/Volatility rationale card with explicit ACCEPT/MODIFY/REJECT", cell_style), Paragraph("No silent modification", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("12 Market Engines", cell_style), Paragraph("Individual settings for Forex, Crypto, Equities, ETFs, Commodities, etc.", cell_style), Paragraph("Risk budget & thresholds", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("AI Model Registry", cell_style), Paragraph("Dynamic API integration (Active, Requested Personas, Deprecated)", cell_style), Paragraph("No hardcoded fake lists", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("Bilingual Arabic/RTL", cell_style), Paragraph("Full Arabic translation with preserved financial terms (Forex, P&L, NAV)", cell_style), Paragraph("dir='rtl' + Cairo font", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("Zero-Localhost API", cell_style), Paragraph("Parameterized apiUrl() with explicit BACKEND OFFLINE alert banner", cell_style), Paragraph("HTTPS production URL", cell_style), Paragraph("COMPLETE", cell_bold)],
        [Paragraph("Git & Vercel Sync", cell_style), Paragraph("Committed and pushed to origin/develop and origin/main", cell_style), Paragraph("Commit 7991886", cell_style), Paragraph("COMPLETE", cell_bold)],
    ]
    t_mat = Table(matrix_data, colWidths=[100, 200, 110, 94])
    t_mat.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_mat)
    story.append(Spacer(1, 8))

    # Verification & Test Results
    story.append(Paragraph("3. Verification & Validation Metrics", h1_style))
    verif_text = (
        "• <b>Python Automated Unit & Integration Tests:</b> 369 / 369 passing (100% pass rate).<br/>"
        "• <b>Next.js 15.2.1 Production Compilation:</b> 6 / 6 routes prerendered with 0 errors.<br/>"
        "• <b>Zero-Cost Pure Quant Default:</b> ZERO_TOKEN_QUANT_MODE = True ($0.00 LLM spend on standard execution).<br/>"
        "• <b>Live Safety Hardlock:</b> ENABLE_LIVE_EXECUTION = False strictly preserved."
    )
    story.append(Paragraph(verif_text, body_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {pdf_path}")


if __name__ == "__main__":
    build_pdf()
