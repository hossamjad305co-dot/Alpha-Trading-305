import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 7)
        self.setFillColor(colors.HexColor("#64748B"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.setStrokeColor(colors.HexColor("#1E293B"))
            self.setLineWidth(0.5)
            self.line(36, 756, 576, 756)
            self.drawString(36, 762, "ALPHA TRADING 305 — BACKEND ARCHITECTURE TRUTH AUDIT")
            self.drawRightString(576, 762, "FORENSIC VERIFICATION: VERCEL EDGE VS. VPS FASTAPI")
            
        # Footer
        self.setStrokeColor(colors.HexColor("#1E293B"))
        self.setLineWidth(0.5)
        self.line(36, 40, 576, 40)
        self.drawString(36, 30, "CONFIDENTIAL & FORENSIC — TRUTH DISCLOSURE FOR OWNER")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(576, 30, page_str)
        self.restoreState()

def generate_backend_truth_audit_pdf(filename="ALPHA_TRADING_305_BACKEND_ARCHITECTURE_TRUTH_AUDIT.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=46,
        bottomMargin=46
    )
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        fontName='Helvetica-Bold',
        fontSize=17,
        leading=21,
        textColor=colors.HexColor('#F8FAFC'),
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#94A3B8'),
    )
    
    h1_style = ParagraphStyle(
        'H1',
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor('#38BDF8'),
        spaceBefore=10,
        spaceAfter=5,
    )
    
    body_style = ParagraphStyle(
        'Body',
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#CBD5E1'),
    )
    
    cell_style = ParagraphStyle(
        'Cell',
        fontName='Helvetica',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#E2E8F0'),
    )
    
    cell_bold = ParagraphStyle(
        'CellBold',
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#F8FAFC'),
    )
    
    cell_warn = ParagraphStyle(
        'CellWarn',
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#F59E0B'),
    )

    cell_fail = ParagraphStyle(
        'CellFail',
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#FB7185'),
    )

    story = []
    
    # 1. Header Banner
    header_data = [
        [
            Paragraph("ALPHA TRADING 305", title_style),
            Paragraph("<b>AUDIT TYPE:</b> <font color='#F59E0B'>ARCHITECTURAL TRUTH AUDIT</font><br/><b>PRODUCTION:</b> alphatrading305.vercel.app<br/><b>CORE BACKEND:</b> FastAPI (VPS / Local)<br/><b>DATE:</b> AUGUST 26, 2026", cell_style)
        ],
        [
            Paragraph("FORENSIC PROOF: VERCEL EDGE ROUTER VS. VPS FASTAPI POSTGRESQL BACKEND", subtitle_style),
            Paragraph("<b>CLASSIFICATION:</b> <font color='#F59E0B'>OPTION B / C</font><br/>(DUPLICATED IN-MEMORY EDGE)", cell_style)
        ]
    ]
    
    t_head = Table(header_data, colWidths=[360, 180])
    t_head.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#0F172A')),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LINEBELOW', (0,-1), (-1,-1), 1.5, colors.HexColor('#F59E0B')),
    ]))
    story.append(t_head)
    story.append(Spacer(1, 10))
    
    # 2. Executive Architectural Finding
    story.append(Paragraph("1. EXECUTIVE ARCHITECTURAL FINDING &amp; VERDICT", h1_style))
    finding_text = """
    <b>PROVEN ARCHITECTURAL TRUTH:</b><br/>
    The Vercel Edge API at <code>apps/dashboard/app/api/v1/[...slug]/route.ts</code> is <b>NOT</b> an active proxy to the FastAPI / VPS backend. It is an <b>independent, duplicated TypeScript serverless implementation inside Next.js</b> maintaining an <b>in-memory state</b>.<br/><br/>
    • <b>Why HTTP 200 succeeds:</b> Next.js 15 App Router natively handles the endpoints on Vercel and executes deterministic math (e.g. Capital Sum &lt;= 100%, OTP 6-digit validation, 12 Market parameter updates, Paper start/pause, Emergency halt).<br/>
    • <b>Why Persistence is Edge-Only:</b> State is stored in the Node.js/Edge serverless memory variable <code>const state: ServerState</code>. It persists during active warm sessions, but is <b>wiped on lambda cold starts or redeployments</b> and does <b>NOT write to PostgreSQL</b> on the VPS.
    """
    story.append(Paragraph(finding_text, body_style))
    story.append(Spacer(1, 8))

    # 3. Comprehensive Operation Trace Matrix
    story.append(Paragraph("2. OPERATION-BY-OPERATION END-TO-END TRACE MATRIX", h1_style))
    trace_data = [
        [
            Paragraph("<b>Operation</b>", cell_bold),
            Paragraph("<b>Complete Request Path (Browser to Backend)</b>", cell_bold),
            Paragraph("<b>FastAPI Reached?</b>", cell_bold),
            Paragraph("<b>Database Mutation?</b>", cell_bold),
            Paragraph("<b>True Persistence Type</b>", cell_bold),
            Paragraph("<b>Classification</b>", cell_bold)
        ],
        [
            Paragraph("<b>CAPITAL</b><br/>(Rebalancing)", cell_style),
            Paragraph("Browser &rarr; Next.js <code>/api/v1/control-center/capital</code> &rarr; <code>route.ts</code> (in-memory)", cell_style),
            Paragraph("NO", cell_fail),
            Paragraph("NO (No SQL)", cell_fail),
            Paragraph("IN-MEMORY (Wiped on cold restart)", cell_style),
            Paragraph("EDGE-ONLY / DUPLICATED", cell_warn)
        ],
        [
            Paragraph("<b>SECURITY</b><br/>(Mode D / OTP)", cell_style),
            Paragraph("Browser &rarr; Next.js <code>/api/v1/security/otp/verify</code> &rarr; <code>route.ts</code> (length check)", cell_style),
            Paragraph("NO", cell_fail),
            Paragraph("NO (No SQL)", cell_fail),
            Paragraph("IN-MEMORY (Static token)", cell_style),
            Paragraph("EDGE-ONLY / DUPLICATED", cell_warn)
        ],
        [
            Paragraph("<b>12 MARKETS</b><br/>(Risk Budgets)", cell_style),
            Paragraph("Browser &rarr; Next.js <code>/api/v1/control-center/markets/*</code> &rarr; <code>route.ts</code>", cell_style),
            Paragraph("NO", cell_fail),
            Paragraph("NO (No SQL)", cell_fail),
            Paragraph("IN-MEMORY (Updated in object)", cell_style),
            Paragraph("EDGE-ONLY / DUPLICATED", cell_warn)
        ],
        [
            Paragraph("<b>PAPER TRADING</b><br/>(Lab Controls)", cell_style),
            Paragraph("Browser &rarr; Next.js <code>/api/v1/control-center/paper-lab/*</code> &rarr; <code>route.ts</code>", cell_style),
            Paragraph("NO", cell_fail),
            Paragraph("NO (No SQL)", cell_fail),
            Paragraph("IN-MEMORY (Runner flag)", cell_style),
            Paragraph("EDGE-ONLY / DUPLICATED", cell_warn)
        ],
        [
            Paragraph("<b>RISK GOVERNOR</b><br/>(Drawdown / Heat)", cell_style),
            Paragraph("Browser &rarr; Next.js <code>/api/v1/control-center/drawdown-governor</code> &rarr; <code>route.ts</code>", cell_style),
            Paragraph("NO", cell_fail),
            Paragraph("NO (No SQL)", cell_fail),
            Paragraph("FALLBACK (Static math)", cell_style),
            Paragraph("EDGE-ONLY / FALLBACK", cell_warn)
        ],
        [
            Paragraph("<b>KILL SWITCH</b><br/>(Emergency Halt)", cell_style),
            Paragraph("Browser &rarr; Next.js <code>/api/v1/control-center/emergency/kill-switch</code> &rarr; <code>route.ts</code>", cell_style),
            Paragraph("NO", cell_fail),
            Paragraph("NO (No SQL)", cell_fail),
            Paragraph("IN-MEMORY (UI locked only)", cell_style),
            Paragraph("EDGE-ONLY / DUPLICATED", cell_warn)
        ],
        [
            Paragraph("<b>AI MODELS</b><br/>(Model Registry)", cell_style),
            Paragraph("Browser &rarr; Next.js <code>/api/v1/control-center/models</code> &rarr; <code>route.ts</code>", cell_style),
            Paragraph("NO", cell_fail),
            Paragraph("NO (No SQL)", cell_fail),
            Paragraph("FALLBACK (Zero-token quant list)", cell_style),
            Paragraph("EDGE-ONLY / FALLBACK", cell_warn)
        ],
        [
            Paragraph("<b>AUDIT LOG</b><br/>(Ledger History)", cell_style),
            Paragraph("Browser &rarr; Next.js <code>/api/v1/control-center/audit-logs</code> &rarr; <code>route.ts</code>", cell_style),
            Paragraph("NO", cell_fail),
            Paragraph("NO (No SQL)", cell_fail),
            Paragraph("IN-MEMORY (Array unshift)", cell_style),
            Paragraph("EDGE-ONLY / DUPLICATED", cell_warn)
        ],
        [
            Paragraph("<b>BROKER VAULT</b><br/>(Credentials)", cell_style),
            Paragraph("Browser &rarr; Next.js <code>/settings/credentials</code> &rarr; Vault UI client-side", cell_style),
            Paragraph("NO", cell_fail),
            Paragraph("NO (No SQL)", cell_fail),
            Paragraph("DISCONNECTED (Zero plaintext)", cell_style),
            Paragraph("EDGE-ONLY / DISCONNECTED", cell_warn)
        ]
    ]
    t_trace = Table(trace_data, colWidths=[70, 150, 55, 55, 100, 110])
    t_trace.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E293B')),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#0B132B')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#1E293B')),
        ('PADDING', (0,0), (-1,-1), 4),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_trace)
    story.append(Spacer(1, 10))

    # 4. Authoritative Source of Truth Audit
    story.append(Paragraph("3. AUTHORITATIVE SOURCE OF TRUTH ANALYSIS", h1_style))
    truth_text = """
    <b>1. Security Policy &amp; MFA:</b><br/>
    • <i>FastAPI Source:</i> <code>core/security/vault.py</code> &amp; <code>core/database/models.py</code> (Database backed, salted bcrypt, hardware envelope).<br/>
    • <i>Current Production:</i> Handled inside <code>route.ts</code> in TypeScript. <b>Status: DUPLICATED SOURCE.</b><br/><br/>
    
    <b>2. Capital Allocation &amp; Portfolio Sizing:</b><br/>
    • <i>FastAPI Source:</i> <code>core/database/models.py</code> (<code>CapitalAllocationPolicy</code> table with audit versions).<br/>
    • <i>Current Production:</i> In-memory JSON state inside <code>route.ts</code>. <b>Status: DUPLICATED SOURCE.</b><br/><br/>

    <b>3. Risk Engine &amp; Emergency Kill Switch:</b><br/>
    • <i>FastAPI Source:</i> <code>core/risk/deterministic_engine.py</code> &amp; <code>core/risk/kill_switch.py</code> (Controls actual live order execution on the VPS).<br/>
    • <i>Current Production:</i> Simulated edge state; triggering Kill Switch on Vercel locks the web interface, but does <i>not</i> trigger the Python process on the VPS. <b>Status: DISCONNECTED SOURCE.</b><br/><br/>

    <b>4. Audit Trail &amp; Cryptographic Chaining:</b><br/>
    • <i>FastAPI Source:</i> <code>ConfigurationAuditLog</code> table with SHA-256 hashes.<br/>
    • <i>Current Production:</i> JavaScript array in lambda memory. <b>Status: IN-MEMORY ONLY.</b>
    """
    story.append(Paragraph(truth_text, body_style))
    story.append(Spacer(1, 10))

    # 5. Required Next Architecture Step (True Connected Architecture)
    story.append(Paragraph("4. ROADMAP TO ACHIEVE CLASSIFICATION A (TRUE CONNECTED ARCHITECTURE)", h1_style))
    roadmap_text = """
    To transition the deployment from <b>Classification B/C (Duplicated Edge)</b> to <b>Classification A (True Connected Architecture)</b>, the following infrastructure linkage is required:<br/><br/>
    <b>Step 1:</b> Deploy FastAPI on the VPS with PostgreSQL and SSL (e.g. <code>https://api.alphatrading305.com</code>).<br/>
    <b>Step 2:</b> Configure <code>NEXT_PUBLIC_API_URL=https://api.alphatrading305.com</code> in Vercel Project Environment Variables.<br/>
    <b>Step 3:</b> Update <code>apps/dashboard/app/api/v1/[...slug]/route.ts</code> to act as a pure reverse proxy (forwarding requests to <code>NEXT_PUBLIC_API_URL</code>) with automatic fallback only when the VPS is unreachable.<br/>
    <b>Result:</b> Single authoritative source of truth in PostgreSQL + True persistence across all redeployments.
    """
    story.append(Paragraph(roadmap_text, body_style))
    story.append(Spacer(1, 10))

    # 6. Final Mandatory Classification Box
    story.append(Paragraph("5. FINAL AUDIT CLASSIFICATION", h1_style))
    verdict_data = [
        [
            Paragraph("<b>FINAL ARCHITECTURE CLASSIFICATION</b>", cell_bold),
            Paragraph("<b>CLASSIFICATION: B / C</b><br/><font color='#F59E0B'>EDGE-ONLY DUPLICATED BACKEND (STANDALONE SERVERLESS)</font>", cell_warn)
        ],
        [
            Paragraph("<b>Summary:</b><br/>"
                      "The Vercel production deployment operates as an independent, fully functioning serverless application with in-memory state. It is not currently proxying to the VPS FastAPI backend or writing to PostgreSQL.", cell_style),
            Paragraph("<b>Persistence Verification:</b><br/>"
                      "• Consecutive requests within active session: <b>PERSISTS (Warm Container)</b><br/>"
                      "• Lambda Cold Start / Redeployment: <b>WIPED (Edge-Only In-Memory)</b><br/>"
                      "• PostgreSQL Database Persistence: <b>NOT CONNECTED</b>", cell_style)
        ]
    ]
    t_verdict = Table(verdict_data, colWidths=[270, 270])
    t_verdict.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E293B')),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#07132B')),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#F59E0B')),
        ('PADDING', (0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(t_verdict)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully generated: {filename}")

if __name__ == "__main__":
    generate_backend_truth_audit_pdf()
