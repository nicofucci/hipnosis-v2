"""
REALITY ENGINE ANALYZER - PDF GENERATOR (FPDF2)
Convierte el reporte de texto e imágenes a PDF usando FPDF2 (Pure Python).
"""

from fpdf import FPDF
import os
import re

class AnalysisPDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 15)
        self.cell(0, 10, 'Reality Engine Analysis Report', border=0, align='C')
        self.ln(20)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')

def convert_report_to_pdf(report_md: str, output_dir: str) -> str:
    """
    Parses simple markdown structure and generates PDF.
    """
    pdf = AnalysisPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Helper to strip non-latin-1 chars (emojis)
    def clean_text(text):
        return text.encode('latin-1', 'replace').decode('latin-1').replace('?', '')

    lines = report_md.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            pdf.ln(5)
            continue
            
        # Clean line for PDF compatibility
        safe_line = clean_text(line.replace('*', ''))
            
        # Parse Headers
        if line.startswith('# '):
            pdf.set_font('helvetica', 'B', 20)
            pdf.cell(0, 10, safe_line[2:], new_x="LMARGIN", new_y="NEXT")
            pdf.ln(5)
        elif line.startswith('## '):
            pdf.set_font('helvetica', 'B', 14)
            pdf.set_text_color(40, 116, 166) # Blue
            pdf.cell(0, 10, safe_line[3:], new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(0, 0, 0)
            pdf.set_font('helvetica', '', 12)
        elif line.startswith('### '):
            pdf.set_font('helvetica', 'B', 12)
            pdf.cell(0, 10, safe_line[4:], new_x="LMARGIN", new_y="NEXT")
            pdf.set_font('helvetica', '', 12)
            
        # Parse Images ![Alt](path)
        elif line.startswith('!['):
            match = re.search(r'\((.*?)\)', line)
            if match:
                img_filename = match.group(1)
                img_path = os.path.join(output_dir, img_filename)
                if os.path.exists(img_path):
                    try:
                        # Scale image to fit width (190mm)
                        pdf.image(img_path, w=170)
                        pdf.ln(5)
                    except Exception as e:
                        print(f"Error loading image {img_path}: {e}")
                else:
                    pdf.set_font('helvetica', 'I', 10)
                    pdf.cell(0, 10, f"[Image not found: {img_filename}]", new_x="LMARGIN", new_y="NEXT")
        
        # Parse Verdict
        elif "**Verdict**:" in line:
            pdf.set_font('helvetica', 'B', 16)
            pdf.set_text_color(211, 84, 0) # Orange
            pdf.cell(0, 10, safe_line, new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(0, 0, 0)
            pdf.set_font('helvetica', '', 12)
            
        # Bullets
        elif line.startswith('- '):
            pdf.set_font('helvetica', '', 12)
            pdf.cell(10) # Indent
            pdf.cell(0, 8, f"{chr(149)} {safe_line[2:]}", new_x="LMARGIN", new_y="NEXT") # Bullet char
        
        # Normal Text
        else:
            pdf.set_font('helvetica', '', 12)
            pdf.multi_cell(0, 8, safe_line) 
            
    output_path = os.path.join(output_dir, "report.pdf")
    pdf.output(output_path)
    return output_path
