import io
from xhtml2pdf import pisa
from ..schema import UnifiedTrustReport
from .html_generator import generate_html

def generate_pdf(report: UnifiedTrustReport) -> bytes:
    html_content = generate_html(report)
    result = io.BytesIO()
    pdf = pisa.pisaDocument(io.StringIO(html_content), result)
    if not pdf.err:
        return result.getvalue()
    else:
        raise Exception("Error generating PDF via xhtml2pdf")
