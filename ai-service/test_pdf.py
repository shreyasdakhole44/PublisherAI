import io
from xhtml2pdf import pisa

html = """<html><body>
<p>Test checkmark: ✓ and ✗</p>
</body></html>"""

result = io.BytesIO()
pdf = pisa.pisaDocument(io.StringIO(html), result)
print("PDF Error:", pdf.err)
if pdf.err:
    print("Logs or something?")
