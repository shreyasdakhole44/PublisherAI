import re
from typing import List, Dict, Any, Optional
from ..schema import UnifiedTrustReport

def _inline_diff(before: str, after: str) -> str:
    if not before and not after: return ""
    if not before: return f'<ins>{after}</ins>'
    if not after: return f'<del>{before}</del>'
    
    # Simple token-based diffing mimicking the frontend logic
    old_tok = re.split(r'(\s+)', before)
    new_tok = re.split(r'(\s+)', after)
    
    res = []
    i, j = 0, 0
    while i < len(old_tok) or j < len(new_tok):
        if i < len(old_tok) and j < len(new_tok) and old_tok[i] == new_tok[j]:
            res.append(old_tok[i])
            i += 1
            j += 1
        else:
            found = False
            for lookahead in range(1, 10):
                if i + lookahead < len(old_tok) and j < len(new_tok) and old_tok[i+lookahead] == new_tok[j]:
                    for k in range(lookahead):
                        if old_tok[i+k].strip():
                            res.append(f'<del>{old_tok[i+k]}</del>')
                        else:
                            res.append(old_tok[i+k])
                    i += lookahead
                    found = True
                    break
                if j + lookahead < len(new_tok) and i < len(old_tok) and new_tok[j+lookahead] == old_tok[i]:
                    for k in range(lookahead):
                        if new_tok[j+k].strip():
                            res.append(f'<ins>{new_tok[j+k]}</ins>')
                        else:
                            res.append(new_tok[j+k])
                    j += lookahead
                    found = True
                    break
            if not found:
                if i < len(old_tok):
                    if old_tok[i].strip():
                        res.append(f'<del>{old_tok[i]}</del>')
                    else:
                        res.append(old_tok[i])
                    i += 1
                if j < len(new_tok):
                    if new_tok[j].strip():
                        res.append(f'<ins>{new_tok[j]}</ins>')
                    else:
                        res.append(new_tok[j])
                    j += 1
    return "".join(res)


def generate_html(report: UnifiedTrustReport) -> str:
    # 1. Styles
    styles = """
    <style>
        @page {
            size: a4 portrait;
            margin: 2cm;
            @frame header {
                -pdf-frame-content: page_header;
                margin-top: 1cm;
                margin-left: 2cm;
                margin-right: 2cm;
                height: 1cm;
            }
            @frame footer {
                -pdf-frame-content: page_footer;
                margin-bottom: 1cm;
                margin-left: 2cm;
                margin-right: 2cm;
                height: 1cm;
            }
        }
        body { font-family: Helvetica, Arial, sans-serif; line-height: 1.5; color: #333; font-size: 11pt; }
        h1, h2, h3, h4 { color: #111; margin-bottom: 0.5em; }
        h1 { font-size: 24pt; font-weight: bold; }
        h2 { font-size: 16pt; border-bottom: 2px solid #ddd; padding-bottom: 5px; margin-top: 1.5em; color: #2563eb; }
        h3 { font-size: 14pt; margin-top: 1.2em; color: #1e40af; }
        
        .header { text-align: right; font-size: 9pt; color: #666; border-bottom: 1px solid #ddd; padding-bottom: 2px; }
        .footer { text-align: center; font-size: 9pt; color: #666; border-top: 1px solid #ddd; padding-top: 2px; }
        
        .title-block { background: #f8fafc; padding: 20px; border: 1px solid #e2e8f0; border-radius: 8px; margin-bottom: 30px; }
        .title-block h1 { margin: 0 0 10px 0; color: #0f172a; }
        .title-meta { font-size: 10pt; color: #475569; margin-bottom: 5px; }
        
        .toc-list { list-style-type: none; padding-left: 0; }
        .toc-list li { margin-bottom: 8px; }
        .toc-list a { text-decoration: none; color: #2563eb; font-weight: bold; }
        
        table { width: 100%; border-collapse: collapse; margin-bottom: 15px; font-size: 10pt; page-break-inside: auto; }
        tr { page-break-inside: avoid; page-break-after: auto; }
        th, td { border: 1px solid #cbd5e1; padding: 8px; text-align: left; vertical-align: top; }
        th { background-color: #f1f5f9; font-weight: bold; color: #334155; }
        thead { display: table-header-group; }
        .col-v1 { background-color: #e0f2fe; }
        
        .status-badge { padding: 3px 6px; border-radius: 4px; font-size: 8pt; font-weight: bold; text-transform: uppercase; }
        .status-applied { background-color: #dcfce7; color: #166534; }
        .status-retained { background-color: #dcfce7; color: #166534; }
        .status-recommended { background-color: #dcfce7; color: #166534; }
        .status-reverted { background-color: #fee2e2; color: #991b1b; }
        .status-high-risk { background-color: #fee2e2; color: #991b1b; }
        .status-uncertain { background-color: #fef9c3; color: #854d0e; }
        .status-needs-review { background-color: #fef9c3; color: #854d0e; }
        .status-not_found { background-color: #f1f5f9; color: #475569; }
        .status-neutral { background-color: #f1f5f9; color: #475569; }
        
        .winning-panel { background-color: #f0fdf4; border: 2px solid #22c55e; padding: 15px; margin: 20px 0; border-radius: 8px; page-break-inside: avoid; }
        .winning-title { font-size: 14pt; color: #166534; font-weight: bold; display: flex; align-items: center; }
        .winning-score { font-size: 24pt; font-weight: bold; color: #15803d; float: right; }
        
        .checklist { margin: 15px 0; padding-left: 20px; }
        .checklist li { margin-bottom: 10px; }
        .check-red { color: #991b1b; font-weight: bold; }
        .check-amber { color: #854d0e; font-weight: bold; }
        .check-grey { color: #475569; font-style: italic; }
        
        .diff-block { background-color: #f8fafc; border: 1px solid #cbd5e1; padding: 10px; margin-bottom: 15px; font-family: "Courier New", Courier, monospace; font-size: 9pt; page-break-inside: avoid; }
        .diff-label { font-weight: bold; color: #475569; font-family: Helvetica, Arial, sans-serif; font-size: 8pt; display: block; margin-bottom: 2px; }
        ins { background-color: #dcfce7; color: #166534; font-weight: bold; text-decoration: none; padding: 0 2px; }
        del { background-color: #fee2e2; color: #991b1b; text-decoration: line-through; padding: 0 2px; }
    </style>
    """
    
    # 2. Header and Footer Components
    # We must handle if files_in_sequence is missing
    file_name = "Unknown"
    if report.section_1_summary and report.section_1_summary.files_in_sequence:
        file_name = report.section_1_summary.files_in_sequence[0].get('file_name', 'Unknown')
        
    header_footer = f"""
    <div id="page_header" class="header">
        Manuscript: {file_name}
    </div>
    <div id="page_footer" class="footer">
        Generated by Editorial Trust Report &bull; Page <pdf:pagenumber>
    </div>
    """
    
    # 3. Title Block
    li_files = ""
    if report.section_1_summary and report.section_1_summary.files_in_sequence:
        for f in report.section_1_summary.files_in_sequence:
            li_files += f"<li>{f.get('label', 'Unknown')}: {f.get('file_name', 'Unknown')}</li>"
            
    title_block = f"""
    <div class="title-block">
        <h1>Editorial Trust Report</h1>
        <div class="title-meta"><strong>Report ID:</strong> {report.report_id}</div>
        <div class="title-meta"><strong>Generated:</strong> {report.generated_at}</div>
        <div class="title-meta"><strong>Files Processed:</strong></div>
        <ul>
            {li_files}
        </ul>
    </div>
    """
    
    # 4. Table of Contents
    toc = """
    <h2>Table of Contents</h2>
    <ul class="toc-list">
        <li><a href="#sec1">1. Version Chain Summary</a></li>
        <li><a href="#sec2">2. Correction Timeline</a></li>
        <li><a href="#sec3">3. Meaningful Change Summary</a></li>
        <li><a href="#sec4">4. Final File Recommendation</a></li>
        <li><a href="#sec5">5. Version Comparison Matrix</a></li>
        <li><a href="#sec6">6. Recommended Actions for Final Print File</a></li>
        <li><a href="#sec7">7. Human Review Queue</a></li>
        <li><a href="#sec8">8. Evidence & Confidence Audit Trail</a></li>
        <li><a href="#sec9">9. Layout & Formatting</a></li>
    </ul>
    <pdf:nextpage />
    """
    
    # 5. Build HTML pieces
    html = [
        "<!DOCTYPE html><html><head><meta charset='utf-8'>",
        styles,
        "</head><body>",
        header_footer,
        title_block,
        toc
    ]
    
    # Section 1
    html.append('<a name="sec1"></a><h2>1. Version Chain Summary</h2>')
    if report.section_1_summary and report.section_1_summary.files_in_sequence:
        for f in report.section_1_summary.files_in_sequence:
            html.append(f"<p><strong>{f.get('label', '')}</strong>: {f.get('file_name', '')} (ID: <code>{f.get('version_id', '')}</code>)</p>")
    if report.section_1_summary and report.section_1_summary.extraction_warnings:
        html.append("<div class='title-block' style='background:#fef9c3; border-color:#fde047;'><strong>Warnings:</strong><ul>")
        for w in report.section_1_summary.extraction_warnings:
            html.append(f"<li>{w}</li>")
        html.append("</ul></div>")

    # Section 2: Correction Timeline
    html.append('<a name="sec2"></a><h2>2. Correction Timeline</h2>')
    if report.section_2_corrections:
        html.append(f"<p><strong>Total Tracked:</strong> {report.section_2_corrections.total_corrections}</p>")
        html.append("<table><thead><tr><th>ID</th><th>Description</th><th>Target Text</th><th>Final Status</th></tr></thead><tbody>")
        
        def get_status_class(status: str) -> str:
            return f"status-badge status-{status.lower()}"
            
        for item in report.section_2_corrections.timeline_items:
            html.append("<tr>")
            html.append(f"<td>{item.correction_id}</td>")
            html.append(f"<td>{item.description}</td>")
            html.append(f"<td>{item.target_text}</td>")
            html.append(f"<td><span class='{get_status_class(item.final_outcome)}'>{item.final_outcome}</span></td>")
            html.append("</tr>")
            
            # Build mini-timeline row
            html.append("<tr><td colspan='4' style='background:#fafafa; font-size:8pt; padding:4px 8px;'>")
            html.append("<strong>Timeline: </strong>")
            history_spans = []
            for h in item.version_history:
                badge = get_status_class('applied' if h.match_type.value != 'none' else 'not_found')
                label = f"{h.version_id}: {'YES' if h.match_type.value != 'none' else 'NO'}"
                history_spans.append(f"<span class='{badge}' style='font-size:7pt; padding:2px 4px; margin-right:5px;'>{label}</span>")
            html.append("".join(history_spans))
            html.append("</td></tr>")
        html.append("</tbody></table>")
    
    # Section 3: Meaningful Change Summary
    html.append('<a name="sec3"></a><h2>3. Meaningful Change Summary</h2>')
    if report.section_3_meaningful_changes:
        s3 = report.section_3_meaningful_changes
        html.append(f"<ul><li>Total Meaningful Diffs: {s3.total_meaningful_diffs}</li>")
        html.append(f"<li>Suppressed Layout Diffs: {s3.suppressed_layout_diffs}</li></ul>")
        
        all_diffs = []
        if s3.high_priority_numeric_diffs: all_diffs.extend(s3.high_priority_numeric_diffs)
        if s3.content_changes: all_diffs.extend(s3.content_changes)
        if s3.relocated_blocks: all_diffs.extend(s3.relocated_blocks)
        
        for diff in all_diffs[:10]: # limit to 10 for brevity in PDF, or render all? Render all.
            html.append(f"<div class='diff-block'>")
            if getattr(diff, 'before_text', None) and getattr(diff, 'after_text', None):
                diff_html = _inline_diff(getattr(diff, 'before_text', ''), getattr(diff, 'after_text', ''))
                html.append(f"<span class='diff-label'>Before ({getattr(diff, 'source_version_id', '')}):</span> {getattr(diff, 'before_text', '')}<br/><br/>")
                html.append(f"<span class='diff-label'>After ({getattr(diff, 'target_version_id', '')}):</span> {diff_html}")
            elif getattr(diff, 'after_text', None):
                html.append(f"<span class='diff-label'>Inserted ({getattr(diff, 'target_version_id', '')}):</span> <ins>{getattr(diff, 'after_text', '')}</ins>")
            elif getattr(diff, 'before_text', None):
                html.append(f"<span class='diff-label'>Deleted ({getattr(diff, 'source_version_id', '')}):</span> <del>{getattr(diff, 'before_text', '')}</del>")
            html.append("</div>")

    # Section 4: Final File Recommendation
    html.append('<a name="sec4"></a><h2>4. Final File Recommendation</h2>')
    if report.section_4_recommendation:
        s4 = report.section_4_recommendation
        html.append(f"<h3>{s4.headline_summary}</h3>")
        html.append("<ul>")
        for b in s4.reasoning_bullets:
            html.append(f"<li>{b}</li>")
        html.append("</ul>")

    # Section 5: Version Comparison Matrix
    html.append('<a name="sec5"></a><h2>5. Version Comparison Matrix & Scoring</h2>')
    s7 = report.section_7_version_matrix
    if s7:
        if isinstance(s7, dict):
            from scoring.schema import Section7_VersionMatrix
            s7 = Section7_VersionMatrix(**s7)
            
        html.append(f"<p><strong>{s7.rationale}</strong></p>")
        
        # Most Accurate Version Callout
        best_versions = []
        if getattr(s4, 'candidate_a', None) and getattr(s4, 'recommended_candidate', '') == 'Candidate_A':
            best_versions.append(s4.candidate_a)
        elif getattr(s4, 'candidate_b', None) and getattr(s4, 'recommended_candidate', '') == 'Candidate_B':
            best_versions.append(s4.candidate_b)
        elif getattr(s4, 'recommended_candidate', '') == 'Tie':
            if getattr(s4, 'candidate_a', None): best_versions.append(s4.candidate_a)
            if getattr(s4, 'candidate_b', None): best_versions.append(s4.candidate_b)
            
        for b_cand in best_versions:
            if isinstance(b_cand, dict):
                score = b_cand.get('compliance_score', 0)
                vid = b_cand.get('version_id', 'Unknown')
                html.append(f"""
                <div class="winning-panel">
                    <div class="winning-score">{score:.1f}/100</div>
                    <div class="winning-title">&#10003; Most Accurate Version: {vid}</div>
                    <p style="margin-top:10px;">{s7.rationale}</p>
                    <hr style="border:0; border-top:1px solid #bbf7d0; margin: 10px 0;">
                    <strong>Baseline Comparison (V1):</strong>
                    <ul style="margin-top:5px; font-size:10pt;">
                """)
                for bullet in getattr(s4, 'reasoning_bullets', []):
                    html.append(f"<li>{bullet}</li>")
                html.append("</ul></div>")
                
        # Matrix Table
        html.append("<table><thead><tr><th>Finding</th>")
        for v in s7.versions:
            col_class = "col-v1" if "V1" in v else ""
            html.append(f"<th class='{col_class}'>{v}</th>")
        html.append("</tr></thead><tbody>")
        
        for row in s7.rows:
            html.append("<tr>")
            html.append(f"<td>{row.label}</td>")
            for v in s7.versions:
                val = row.cells.get(v, "-")
                col_class = "col-v1" if "V1" in v else ""
                html.append(f"<td class='{col_class}'>{val}</td>")
            html.append("</tr>")
        html.append("</tbody></table>")
        
    # Section 6: Recommended Actions for Final Print File
    html.append('<a name="sec6"></a><h2>6. Recommended Actions for Final Print File</h2>')
    
    content_actions = []
    if report.section_2_corrections:
        for item in report.section_2_corrections.timeline_items:
            if item.final_outcome.value in ['reverted', 'uncertain']:
                severity_class = "check-red" if item.final_outcome.value == 'reverted' else "check-amber"
                content_actions.append(f"<li><span class='{severity_class}'>[{item.final_outcome.value.upper()}]</span> {item.description} (Target: '{item.target_text}')</li>")
            
    layout_actions = []
    if getattr(report, 'section_8_layout_formatting', None):
        s8 = report.section_8_layout_formatting
        if isinstance(s8, dict):
            from layout_diff.schema import Section8_LayoutFormatting
            s8 = Section8_LayoutFormatting(**s8)
        for f in s8.findings:
            severity_class = "check-grey"
            layout_actions.append(f"<li><span class='{severity_class}'>[FORMAT]</span> Page {f.page}: {f.field} changed from {f.baseline_value} to {f.this_version_value}</li>")
            
    if content_actions or layout_actions:
        if content_actions:
            html.append("<h3>Content Corrections Needed</h3><ul class='checklist'>")
            html.append("".join(content_actions))
            html.append("</ul>")
        if layout_actions:
            html.append("<h3>Layout & Formatting to Verify</h3><ul class='checklist'>")
            html.append("".join(layout_actions))
            html.append("</ul>")
    else:
        html.append("<p>No recommended actions required. File is clean.</p>")
        
    # Section 7: Human Review Queue
    html.append('<a name="sec7"></a><h2>7. Human Review Queue</h2>')
    if report.section_5_review_queue:
        s5 = report.section_5_review_queue
        if s5.requires_human_attention:
            html.append(f"<p><strong>{s5.pending_items_count} items require human review.</strong></p><ul>")
            for q in s5.queue_items:
                html.append(f"<li><strong>{q.finding_id}</strong> ({q.finding_type}): {q.routing_reason}</li>")
            html.append("</ul>")
        else:
            html.append("<p>No items require human review.</p>")

    # Section 8: Evidence & Confidence Audit Trail
    html.append('<a name="sec8"></a><h2>8. Evidence & Confidence Audit Trail</h2>')
    if report.section_6_evidence:
        for a in report.section_6_evidence.audit_trail:
            html.append(f"<p><span class='status-badge status-neutral'>{a['tier'].upper()}</span> <strong>{a['finding_id']}</strong>: {a['explanation']} (Score: {a.get('confidence_score', 0):.2f})</p>")
        
    # Section 9: Layout & Formatting (raw details)
    html.append('<a name="sec9"></a><h2>9. Layout & Formatting Differences</h2>')
    if getattr(report, 'section_8_layout_formatting', None):
        s8 = report.section_8_layout_formatting
        if isinstance(s8, dict):
            from layout_diff.schema import Section8_LayoutFormatting
            s8 = Section8_LayoutFormatting(**s8)
        if s8.findings:
            html.append("<table><thead><tr><th>Version</th><th>Page</th><th>Field</th><th>Baseline</th><th>This Version</th><th>Change</th></tr></thead><tbody>")
            for f in s8.findings:
                html.append(f"<tr><td>{f.version}</td><td>{f.page}</td><td>{f.field}</td><td>{f.baseline_value}</td><td>{f.this_version_value}</td><td>{f.change_type}</td></tr>")
            html.append("</tbody></table>")
        else:
            html.append("<p>No layout differences found.</p>")
    else:
        html.append("<p>No layout formatting section available.</p>")

    html.append("</body></html>")
    return "\n".join(html)
