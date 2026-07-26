from weasyprint import HTML
from flask import render_template
from datetime import datetime


def generate_pdf_report(project, context):
    ctx = dict(context) if context else {}
    ctx.pop('project', None)
    ctx.setdefault('generated_date', datetime.now().strftime('%Y-%m-%d %H:%M'))
    html = render_template('report_pdf.html', project=project, **ctx)
    pdf = HTML(string=html).write_pdf()
    return pdf