from fpdf import FPDF
from weasyprint import HTML
from flask import render_template
from datetime import datetime


def generate_pdf_report(project, context):
    # Ensure we don't pass 'project' twice to render_template
    ctx = dict(context) if context else {}
    ctx.pop('project', None)
    ctx.setdefault('generated_date', datetime.now().strftime('%Y-%m-%d %H:%M'))
    html = render_template('report_pdf.html', project=project, **ctx)
    pdf = HTML(string=html, base_url='.').write_pdf()
    return pdf

class ReportPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, 'Solar System Design Report', ln=True, align='C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', '', 10)
        self.cell(0, 10, f'Page {self.page_no()}', align='C')


def generate_report(output_path, title, sections):
    pdf = ReportPDF()
    pdf.add_page()
    pdf.set_font('Arial', '', 12)

    pdf.cell(0, 10, title, ln=True)
    pdf.ln(5)

    for heading, body in sections:
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, heading, ln=True)
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 6, body)
        pdf.ln(3)

    pdf.output(output_path)
