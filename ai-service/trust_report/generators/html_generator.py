import markdown
from ..schema import UnifiedTrustReport
from .markdown_generator import generate_markdown

def generate_html(report: UnifiedTrustReport) -> str:
    md_text = generate_markdown(report)
    html_content = markdown.markdown(md_text, extensions=['tables', 'fenced_code'])
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Trust Report</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; line-height: 1.6; color: #333; max-width: 900px; margin: 0 auto; padding: 2rem; }}
        h1, h2, h3 {{ color: #111; }}
        h2 {{ border-bottom: 1px solid #eee; padding-bottom: 0.5rem; margin-top: 2rem; }}
        blockquote {{ border-left: 4px solid #eab308; padding-left: 1rem; margin-left: 0; color: #666; background: #fefce8; padding: 1rem; }}
        code {{ background: #f4f4f4; padding: 0.2rem 0.4rem; border-radius: 3px; font-size: 85%; }}
        .badge {{ display: inline-block; padding: 0.25em 0.4em; font-size: 75%; font-weight: 700; line-height: 1; text-align: center; white-space: nowrap; vertical-align: baseline; border-radius: 0.25rem; }}
    </style>
</head>
<body>
    {html_content}
</body>
</html>
"""
    return html
