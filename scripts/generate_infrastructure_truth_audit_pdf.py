"""Alpha Trading 305 - Infrastructure Truth Audit PDF Generator."""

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
        self.drawString(145, 750, "// INFRASTRUCTURE TRUTH AUDIT (ZERO-MOCK VERIFICATION)")

        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(54, 742, 558, 742)

        # Running Footer
        self.line(54, 45, 558, 45)
        self.drawString(54, 32, "STRICT TRUTH AUDIT — REAL VS MOCK / FALLBACK DISCLOSURE")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 32, page_str)
        self.restoreState()


def build_pdf():
    pdf_path = "ALPHA_TRADING_305_INFRASTRUCTURE_TRUTH_AUDIT.pdf"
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
        fontSize=15,
        leading=19,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=3,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#475569"),
        spaceAfter=8,
    )
    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=12.5,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=6,
        spaceAfter=3,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=10.5,
        textColor=colors.HexColor("#334155"),
        spaceAfter=3.5,
    )
    cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=6.8,
        leading=8.8,
        textColor=colors.HexColor("#1e293b"),
    )
    cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=6.8,
        leading=8.8,
        textColor=colors.HexColor("#0f172a"),
    )

    story = []

    # Title & Metadata
    story.append(Paragraph("ALPHA TRADING 305", title_style))
    story.append(Paragraph("INFRASTRUCTURE TRUTH AUDIT — REAL VS MOCK DISCLOSURE REPORT", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=5))

    # Section 1: Executive Audit Summary & Truth Protocol
    story.append(Paragraph("1. Executive Summary & Forensic Truth Protocol", h1_style))
    p1 = (
        "This forensic audit strictly evaluates the real production state of ALPHA TRADING 305 without assumptions. "
        "Every telemetry metric, backend route, database connection, and VPS service has been tested and classified into "
        "one of five categories: <b>REAL</b>, <b>MOCK</b>, <b>FALLBACK</b>, <b>UNAVAILABLE</b>, or <b>NOT VERIFIED</b>. "
        "The frontend is deployed live on Vercel (<code>https://dashboard-sigma-seven-93.vercel.app</code>), but the FastAPI backend "
        "is not yet deployed as a public HTTPS cloud service, causing frontend requests to gracefully drop to local fallback mode."
    )
    story.append(Paragraph(p1, body_style))

    # Section 2: 15-Point Infrastructure Forensic Matrix
    story.append(Paragraph("2. Fifteen-Point Infrastructure Truth Matrix", h1_style))
    matrix_data = [
        [Paragraph("Infrastructure Item", cell_bold), Paragraph("Observed Production Reality", cell_bold), Paragraph("Truth Classification", cell_bold)],
        [Paragraph("1. FastAPI Production URL", cell_style), Paragraph("NEXT_PUBLIC_API_URL is unconfigured; falls back to same-origin relative path /api/v1", cell_style), Paragraph("UNCONFIGURED", cell_bold)],
        [Paragraph("2. /api/v1 Endpoint Reachability", cell_style), Paragraph("https://dashboard-sigma-seven-93.vercel.app/api/v1 returns HTTP 404 (No backend on Vercel)", cell_style), Paragraph("UNAVAILABLE (404)", cell_bold)],
        [Paragraph("3. Real HTTP Status & Latency", cell_style), Paragraph("safeFetchJson accurately catches HTTP 404 / network errors and triggers offline notice", cell_style), Paragraph("REAL (ERROR CATCH)", cell_bold)],
        [Paragraph("4. VPS Hostname / Provider / IP", cell_style), Paragraph("Hostinger KVM / 185.193.***.*** is a static frontend UI card; no live daemon agent wired", cell_style), Paragraph("MOCK", cell_bold)],
        [Paragraph("5. PostgreSQL Database Status", cell_style), Paragraph("Backend default is sqlite+aiosqlite:///./alpha_trading_305.db; Postgres card is mockup", cell_style), Paragraph("MOCK (SQLITE LOCAL)", cell_bold)],
        [Paragraph("6. Redis Cache Status", cell_style), Paragraph("core/cache/redis_client.py uses in-memory dict fallback; Redis 7.2 card is mockup", cell_style), Paragraph("MOCK (IN-MEMORY)", cell_bold)],
        [Paragraph("7. Qdrant Vector DB Status", cell_style), Paragraph("Static telemetry entry in infrastructure-panel.tsx; no live Qdrant cluster connected", cell_style), Paragraph("MOCK", cell_bold)],
        [Paragraph("8. Nginx / SSL HTTPS Status", cell_style), Paragraph("Vercel Edge provides real SSL (Let's Encrypt); VPS Nginx status card is mockup", cell_style), Paragraph("REAL (VERCEL) / MOCK (VPS)", cell_bold)],
        [Paragraph("9. Docker Daemon Services", cell_style), Paragraph("RUNNING (6 Containers) is a static UI string; no Docker socket telemetry query", cell_style), Paragraph("MOCK", cell_bold)],
        [Paragraph("10. Vercel Production Deployment", cell_style), Paragraph("dpl_26kcWKT4kQdhJFSWeedw3T9n8Eca (Next.js 15.5.24) is live, healthy, and verified", cell_style), Paragraph("REAL", cell_bold)],
        [Paragraph("11. NEXT_PUBLIC_API_URL Config", cell_style), Paragraph("Undefined in Vercel environment; getApiBaseUrl() evaluates to relative path", cell_style), Paragraph("UNCONFIGURED", cell_bold)],
        [Paragraph("12. Zero Localhost in Prod Client", cell_style), Paragraph("0 occurrences of localhost/127.0.0.1 in production frontend fetch calls (Grep verified)", cell_style), Paragraph("REAL", cell_bold)],
        [Paragraph("13. Infrastructure Telemetry Source", cell_style), Paragraph("API offline state is REAL; VPS CPU/RAM/Disk hardware counters are static MOCK", cell_style), Paragraph("PARTIALLY REAL", cell_bold)],
        [Paragraph("14. Hardcoded Fallback Values", cell_style), Paragraph("Identified initial state fallbacks for NAV ($25k), P&L (+$380), DD (0.42%), and models (18)", cell_style), Paragraph("FALLBACK", cell_bold)],
        [Paragraph("15. NAV & Capital Authoritative Source", cell_style), Paragraph("Displays initial React state constants ($25,000.00) because backend is offline on Vercel", cell_style), Paragraph("FALLBACK (INITIAL STATE)", cell_bold)],
    ]
    t_mat = Table(matrix_data, colWidths=[120, 274, 110])
    t_mat.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 1.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
    ]))
    story.append(t_mat)
    story.append(Spacer(1, 4))

    # Section 3: Summary of Verified Real Subsystems
    story.append(Paragraph("3. Summary of Verified Real Subsystems vs Fallbacks", h1_style))
    p3 = (
        "• <b>Real Verified Components:</b> Vercel Production Deployment, Next.js 15.5.24 App Router, Arabic RTL + Cairo font, "
        "Zero-Localhost client isolation, Live execution hardlock (<code>ENABLE_LIVE_EXECUTION = False</code>), "
        "Zero-token pure quant execution (<code>ZERO_TOKEN_QUANT_MODE = True</code>), and 369/369 Pytest automated test suite.<br/>"
        "• <b>Mock / Fallback Components:</b> Public FastAPI cloud hosting, VPS hardware CPU/RAM/Disk live polling, "
        "PostgreSQL cloud cluster, Redis cloud cluster, Qdrant vector store, and live NAV dynamic database persistence."
    )
    story.append(Paragraph(p3, body_style))

    # Section 4: Final Truth Verdict
    story.append(Paragraph("4. Mandatory Final Verdict", h1_style))
    v_data = [
        [Paragraph("Audit Dimension", cell_bold), Paragraph("Evaluation Summary", cell_bold), Paragraph("Verdict", cell_bold)],
        [Paragraph("Frontend Production Deployment", cell_style), Paragraph("Vercel Edge live at dashboard-sigma-seven-93.vercel.app", cell_style), Paragraph("VERIFIED (REAL)", cell_bold)],
        [Paragraph("Backend Cloud Infrastructure", cell_style), Paragraph("FastAPI / PostgreSQL / Redis not yet hosted on public cloud", cell_style), Paragraph("NOT CONNECTED", cell_bold)],
        [Paragraph("Overall Infrastructure Status", cell_style), Paragraph("Frontend verified; Backend cloud deployment pending", cell_style), Paragraph("PARTIALLY VERIFIED", cell_bold)],
    ]
    t_v = Table(v_data, colWidths=[140, 260, 104])
    t_v.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    story.append(t_v)
    story.append(Spacer(1, 4))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {pdf_path}")


if __name__ == "__main__":
    build_pdf()
