import os
import sys
import html
import re
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

sys.path.insert(0, os.path.abspath("."))
from docs.content.en import ALL_EN_CHAPTERS

def clean_html_for_docx(text):
    if not text:
        return ""
    # Unescape HTML entities (&ge; -> >=, etc.)
    text = html.unescape(text)
    # Remove HTML tags
    text = re.sub(r'<.*?>', '', text)
    # Remove invalid XML characters
    text = "".join(c for c in text if c.isprintable() or c in "\n\r\t")
    return text.strip()

def set_cell_background(cell, fill_hex):
    tcPr = cell._element.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def generate_master_docx(output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc = docx.Document()
    
    # Page setup - A4 with 0.75 in margins
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        
    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Segoe UI'
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGBColor(30, 41, 59)
    normal_style.paragraph_format.line_spacing = 1.25
    normal_style.paragraph_format.space_after = Pt(6)
    
    # Cover Section
    cover_p = doc.add_paragraph()
    cover_p.paragraph_format.space_before = Pt(40)
    cover_p.paragraph_format.space_after = Pt(12)
    badge = cover_p.add_run("QUANTITATIVE AI SYSTEMS BLUEPRINT\n")
    badge.font.size = Pt(9.5)
    badge.font.bold = True
    badge.font.color.rgb = RGBColor(2, 132, 199)
    
    title_run = cover_p.add_run("Alpha Trading 305\nMaster Technical Blueprint")
    title_run.font.size = Pt(26)
    title_run.font.bold = True
    title_run.font.color.rgb = RGBColor(15, 23, 42)
    
    sub_p = doc.add_paragraph("Enterprise System Architecture, Multi-Agent AI Swarm & Deterministic Pre-Trade Risk Engine")
    sub_p.runs[0].font.size = Pt(12.5)
    sub_p.runs[0].font.color.rgb = RGBColor(100, 116, 139)
    sub_p.paragraph_format.space_after = Pt(30)
    
    # Metadata Table
    meta_table = doc.add_table(rows=6, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_data = [
        ("System Code:", "ALPHA-305-PROD"),
        ("Release Version:", "1.0.0 (Production Master Blueprint)"),
        ("Document Classification:", "RESTRICTED INSTITUTIONAL"),
        ("Regulatory Compliance:", "SEC Rule 15c3-5 / MiFID II RTS 6"),
        ("Authoring System:", "Lead Quantitative & AI Architecture Team"),
        ("Build Timestamp:", "2026-08-21 (Automated Verification Engine)")
    ]
    for idx, (label, val) in enumerate(meta_data):
        row = meta_table.rows[idx]
        cell_0 = row.cells[0]
        cell_1 = row.cells[1]
        cell_0.width = Inches(2.2)
        cell_1.width = Inches(4.5)
        cell_0.paragraphs[0].text = label
        cell_0.paragraphs[0].runs[0].font.bold = True
        cell_0.paragraphs[0].runs[0].font.color.rgb = RGBColor(2, 132, 199)
        cell_1.paragraphs[0].text = val
        set_cell_background(cell_0, "F8FAFC")
        set_cell_background(cell_1, "F8FAFC")
        set_cell_margins(cell_0, 60, 60, 100, 100)
        set_cell_margins(cell_1, 60, 60, 100, 100)
        
    doc.add_page_break()
    
    # Table of Contents Header
    toc_p = doc.add_paragraph("Table of Contents")
    toc_p.runs[0].font.size = Pt(18)
    toc_p.runs[0].font.bold = True
    toc_p.runs[0].font.color.rgb = RGBColor(15, 23, 42)
    toc_p.paragraph_format.space_after = Pt(15)
    
    for ch in ALL_EN_CHAPTERS:
        item_p = doc.add_paragraph()
        item_p.paragraph_format.space_after = Pt(3)
        num_run = item_p.add_run(f"Chapter {ch['num']}: ")
        num_run.font.bold = True
        num_run.font.color.rgb = RGBColor(2, 132, 199)
        title_run = item_p.add_run(ch['title'])
        title_run.font.color.rgb = RGBColor(15, 23, 42)
        
    doc.add_page_break()
    
    # Chapters Content
    for ch in ALL_EN_CHAPTERS:
        # Chapter Heading
        ch_p = doc.add_paragraph()
        ch_p.paragraph_format.space_before = Pt(20)
        ch_p.paragraph_format.space_after = Pt(6)
        num_run = ch_p.add_run(f"CHAPTER {ch['num']}\n")
        num_run.font.size = Pt(10)
        num_run.font.bold = True
        num_run.font.color.rgb = RGBColor(2, 132, 199)
        
        title_run = ch_p.add_run(ch['title'])
        title_run.font.size = Pt(16)
        title_run.font.bold = True
        title_run.font.color.rgb = RGBColor(15, 23, 42)
        
        # Diagram if present
        if ch.get("diagram"):
            png_path = os.path.join("Alpha_Trading_305_Deliverables", "diagrams", f"{ch['diagram']}.png")
            if os.path.exists(png_path):
                diag_p = doc.add_paragraph()
                diag_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                diag_p.paragraph_format.space_before = Pt(10)
                diag_p.paragraph_format.space_after = Pt(4)
                run = diag_p.add_run()
                run.add_picture(png_path, width=Inches(6.2))
                cap_p = doc.add_paragraph(f"Architectural Schematic {ch['num']}: {ch['title']}")
                cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cap_p.runs[0].font.size = Pt(8.5)
                cap_p.runs[0].font.italic = True
                cap_p.runs[0].font.color.rgb = RGBColor(100, 116, 139)
                
        # Sections
        for sec in ch.get("sections", []):
            sec_p = doc.add_paragraph()
            sec_p.paragraph_format.space_before = Pt(12)
            sec_p.paragraph_format.space_after = Pt(4)
            sec_run = sec_p.add_run(f"{sec['num']} {sec['title']}")
            sec_run.font.size = Pt(12)
            sec_run.font.bold = True
            sec_run.font.color.rgb = RGBColor(30, 41, 59)
            
            raw_content = sec['content']
            
            # Extract paragraphs
            paras = re.findall(r'<p>(.*?)</p>', raw_content, flags=re.DOTALL)
            for p_text in paras:
                clean_text = clean_html_for_docx(p_text)
                if clean_text:
                    doc.add_paragraph(clean_text)
                    
            # Extract bullet lists
            bullets = re.findall(r'<li>(.*?)</li>', raw_content, flags=re.DOTALL)
            for b_text in bullets:
                clean_b = clean_html_for_docx(b_text)
                if clean_b:
                    doc.add_paragraph(clean_b, style='List Bullet')
                    
            # Extract code blocks
            codes = re.findall(r'<pre><code>(.*?)</code></pre>', raw_content, flags=re.DOTALL)
            for c_text in codes:
                clean_c = clean_html_for_docx(c_text)
                if clean_c:
                    code_p = doc.add_paragraph()
                    code_p.paragraph_format.space_before = Pt(6)
                    code_p.paragraph_format.space_after = Pt(6)
                    run = code_p.add_run(clean_c)
                    run.font.name = 'Consolas'
                    run.font.size = Pt(8.5)
                    run.font.color.rgb = RGBColor(30, 41, 59)
                    
            # Callouts
            for callout in sec.get("callouts", []):
                call_p = doc.add_paragraph()
                call_p.paragraph_format.space_before = Pt(8)
                call_p.paragraph_format.space_after = Pt(8)
                c_title = clean_html_for_docx(callout.get('title', ''))
                c_text = clean_html_for_docx(callout.get('text', ''))
                call_run = call_p.add_run(f"[PROPOSED / RECOMMENDATION] {c_title}: {c_text}")
                call_run.font.size = Pt(9.5)
                call_run.font.italic = True
                call_run.font.color.rgb = RGBColor(180, 83, 9)
                
    doc.save(output_path)
    print(f"Generated DOCX master at: {output_path} (Size: {os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out_file = os.path.abspath("Alpha_Trading_305_Deliverables/Alpha_Trading_305_Master_Blueprint_Source.docx")
    generate_master_docx(out_file)
