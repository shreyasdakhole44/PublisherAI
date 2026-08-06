from ..schema import UnifiedTrustReport

def generate_markdown(report: UnifiedTrustReport) -> str:
    md = []
    md.append(f"# Editorial Trust Report")
    md.append(f"**Report ID:** `{report.report_id}`  ")
    md.append(f"**Generated:** `{report.generated_at}`\n")
    
    # Section 1
    s1 = report.section_1_summary
    md.append("## Section 1: Version Chain Summary")
    for f in s1.files_in_sequence:
        md.append(f"- **{f['label']}**: {f['file_name']} (ID: `{f['version_id']}`)")
    if s1.extraction_warnings:
        md.append("\n> **Extraction Warnings Detected!**")
        for w in s1.extraction_warnings:
            md.append(f"> - {w}")
    md.append("")
            
    # Section 2
    s2 = report.section_2_corrections
    md.append("## Section 2: Correction Timeline")
    md.append(f"**Total Corrections Tracked:** {s2.total_corrections}")
    md.append(f"- Applied: {s2.summary_counts['applied']}")
    md.append(f"- Retained: {s2.summary_counts['retained']}")
    md.append(f"- Reverted: {s2.summary_counts['reverted']}")
    md.append(f"- Missing: {s2.summary_counts['missing']}\n")
    
    # Section 3
    s3 = report.section_3_meaningful_changes
    md.append("## Section 3: Meaningful Change Summary")
    md.append(f"- Total Meaningful Diffs: {s3.total_meaningful_diffs}")
    md.append(f"- Suppressed Layout Diffs: {s3.suppressed_layout_diffs}")
    md.append(f"- High Priority Numeric Shifts: {len(s3.high_priority_numeric_diffs)}\n")
    
    # Section 4
    s4 = report.section_4_recommendation
    md.append("## Section 4: Final File Recommendation")
    md.append(f"**{s4.headline_summary}**")
    for b in s4.reasoning_bullets:
        md.append(f"- {b}")
    md.append("")
    
    # Section 5
    s5 = report.section_5_review_queue
    md.append("## Section 5: Human Review Queue")
    if s5.requires_human_attention:
        md.append(f"> **{s5.pending_items_count} items require human review.**")
        for q in s5.queue_items:
            md.append(f"- **{q.finding_id}** ({q.finding_type}): {q.routing_reason}")
    else:
        md.append("No items require human review. All findings meet high confidence thresholds.\n")
    md.append("")
    
    # Section 6
    s6 = report.section_6_evidence
    md.append("## Section 6: Evidence & Confidence Audit Trail")
    for a in s6.audit_trail:
        md.append(f"- `[{a['tier'].upper()}]` **{a['finding_id']}**: {a['explanation']} (Score: {a['confidence_score']:.2f})")
        
    # Section 7
    if hasattr(report, 'section_7_version_matrix') and report.section_7_version_matrix:
        s7 = report.section_7_version_matrix
        if isinstance(s7, dict):
            from scoring.schema import Section7_VersionMatrix
            s7 = Section7_VersionMatrix(**s7)
        md.append("\n## Section 7: Version Comparison Matrix & Scoring")
        md.append(f"**{s7.rationale}**\n")
        
        # Build Markdown Table
        headers = ["Finding"] + s7.versions
        md.append("| " + " | ".join(headers) + " |")
        md.append("| " + " | ".join(["---"] * len(headers)) + " |")
        
        for row in s7.rows:
            cells = [row.label]
            for v in s7.versions:
                cells.append(row.cells.get(v, "-"))
            md.append("| " + " | ".join(cells) + " |")
            
    # Section 8
    if hasattr(report, 'section_8_layout_formatting') and report.section_8_layout_formatting:
        s8 = report.section_8_layout_formatting
        if isinstance(s8, dict):
            from layout_diff.schema import Section8_LayoutFormatting
            s8 = Section8_LayoutFormatting(**s8)
        md.append("\n## Section 8: Layout & Formatting Differences")
        md.append("> *These are layout/formatting differences only - they do not affect tracked corrections or content accuracy, shown here for production/typesetting QA purposes.*\n")
        
        if s8.findings:
            md.append("| Version | Page | Field | Baseline | This Version | Change |")
            md.append("|---|---|---|---|---|---|")
            for f in s8.findings:
                md.append(f"| {f.version} | {f.page} | {f.field} | {f.baseline_value} | {f.this_version_value} | {f.change_type} |")
        else:
            md.append("No layout or formatting differences detected relative to the baseline.")
            
    return "\n".join(md)
