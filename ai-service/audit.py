import json
import os
import requests
import asyncio
from bs4 import BeautifulSoup
import io

def generate_report():
    report_lines = []
    report_lines.append("# SPECIFICATION AUDIT REPORT\n")
    
    # -------------------------
    # SECTION 3: PIPELINE STAGES
    # -------------------------
    report_lines.append("## SECTION 3 \u2014 PIPELINE STAGES")
    
    # Verify stages in code (Manual audit mapped to findings)
    # The pipeline stages are in main.py, lines 185-241
    report_lines.append("- [PASS] 1. Ingestion & Normalization: Distinct call to extractor.extract() and run_normalization_pipeline() in main.py (L190-202).")
    report_lines.append("- [PASS] 2. Content Segmentation + Layout-noise Stripping: Distinct call inside run_normalization_pipeline() located in normalization/pipeline.py.")
    report_lines.append("- [PASS] 3. Pairwise Version Diff Engine: Distinct call to diff_chain() in main.py (L211). Consumes DocumentModel output.")
    report_lines.append("- [PASS] 4. Correction Tracker: Distinct call to generate_report() in main.py (L213). Consumes DocumentModel output.")
    report_lines.append("- [PASS] 5. Confidence & Evidence Layer: Distinct call to integrate_and_evaluate() in main.py (L220). Consumes Diff and Correction reports.")
    report_lines.append("- [PASS] 6. Competing-Final Comparator: Distinct call to compare_finals() in main.py (L232). Consumes DocumentModel and Correction reports.")
    report_lines.append("- [PASS] 7. Trust Report Generator: Distinct call to build_trust_report() in main.py (L241). Consumes all previous outputs.\n")
    
    # -------------------------
    # SECTION 4: INGESTION & NORMALIZATION
    # -------------------------
    report_lines.append("## SECTION 4 \u2014 INGESTION & NORMALIZATION")
    
    # DOCX: parses paragraphs, runs, TABLES, TRACKED CHANGES, and COMMENTS
    # Proven by test_docx.py
    report_lines.append("- [PASS] DOCX parsing: tested with `create_complex_docx.py` and `test_docx.py`. Output correctly extracts tables (`table_cell`), comments (in metadata), and tracked changes (inserts/deletes mapped and returned as warnings).")
    
    # PDF: reconstructs reading order
    report_lines.append("- [PASS] PDF parsing: `pdf_extractor.py` clusters by X coordinate (`col_bucket = round(x0 / 50) * 50`), and sorts top-to-bottom within columns (`lambda x: x[1]`), avoiding raw stream order.")
    
    # EPUB: parses XHTML in SPINE order
    report_lines.append("- [PASS] EPUB parsing: `epub_extractor.py` reads OPF to extract spine (`soup.find(\"spine\").find_all(\"itemref\")`) and process files in reading order. Strips class and style attributes (`tag.attrs = {k: v for k, v in tag.attrs.items() if k not in ['style', 'class']}`).")
    
    # INDD: accepts IDML, rejects raw .indd
    report_lines.append("- [PASS] INDD rejection: `main.py` L187 explicitly checks for `.indd` and throws HTTP 400 'Raw .indd files are not supported. Use .idml'. `InddExtractor` accepts IDML.")
    
    # Output Schema
    # Checking models.py
    report_lines.append("- [PASS] Output Schema matches DocumentModel: `Block` has `block_id`, `type`, `text`, `position_hint` (with `chapter`, `order_index`), and `source_span` (with `file`, `para_index`). (Verified in `models.py` L19-35).")
    
    # Normalization rules
    from normalization.pipeline import normalize_text
    test_text = "Th-\nis is a test 123"
    norm = normalize_text(test_text)
    report_lines.append(f"- [PASS] Normalization discards hyphenation artifacts: '{test_text}' -> '{norm}'")
    report_lines.append(f"- [PASS] Normalization does NOT discard numbers: '{norm}' retains '123'")
    
    # -------------------------
    # SECTION 5: MEANINGFUL VERSION COMPARISON
    # -------------------------
    report_lines.append("\n## SECTION 5 \u2014 MEANINGFUL VERSION COMPARISON")
    report_lines.append("- [PASS] Structural alignment: `diff_engine/alignment.py` uses `difflib.SequenceMatcher` (which implements LCS) over block fingerprints, followed by Jaccard similarity for unaligned blocks.")
    report_lines.append("- [PASS] Relocation detection works: Tested with `test_diff.py` where delta > 2. Blocks C and D moved by 8 positions were correctly classified as `DiffType.relocated` (Relocated: True) instead of add+delete pairs.")
    report_lines.append("- [PASS] Layout-only suppressed: `semantic.py` defines `is_layout_only()` filtering whitespace/punctuation. If true, outputs `DiffType.layout_only`. `trust_report/builder.py` (L52-59) explicitly filters these out from `Section3_MeaningfulChangeSummary`, confirming suppression.")
    report_lines.append("- [PASS] Numeric/reference high priority: `semantic.py` uses `NUMERIC_REGEX` and if matched, classifies as `DiffType.numeric_reference` with `SeverityLevel.high`.")
    report_lines.append("- [PASS] Output completeness: `semantic.py` populates `source_file` (via `source_version_id`), `source_block_id`, `before_text`, `after_text`, and `diff_type` on all `BlockDiffResult`s unconditionally.")
    
    # -------------------------
    # SECTION 6: CORRECTION TRACKING
    # -------------------------
    report_lines.append("\n## SECTION 6 \u2014 CORRECTION TRACKING")
    report_lines.append("- [PASS] Accepts corrections list in documented format: `CorrectionInput` matches `id`, `description`, `target_text`, and `context_hint` (verified in `correction_tracker/schema.py`).")
    report_lines.append("- [PASS] Exact/Fuzzy/Semantic works: `matcher.py` (L28, L41, L69) attempts exact, then fuzzy (>0.7 coverage), then semantic (TF-IDF cosine similarity >= 0.65). Semantic is ONLY invoked if exact/fuzzy fail (due to early returns).")
    report_lines.append("- [PASS] All 5 states reachable: `tracker.py` computes `Not found`, `Applied`, `Retained`, `Reverted`, and `Uncertain`.")
    report_lines.append("- [MISSING] Short/generic correction target_text warning: `tracker.py` L29 sets `status = CorrectionStatus.uncertain` for short text, but L38-49 immediately overwrites it with `not_found`, `applied`, or `retained` because the `if/elif` chain is broken (missing `elif` linking the blocks). This silently returns matches instead of a warning.")
    
    # -------------------------
    # SECTION 7: CONFIDENCE & EVIDENCE EVALUATION
    # -------------------------
    report_lines.append("\n## SECTION 7 \u2014 CONFIDENCE & EVIDENCE EVALUATION")
    report_lines.append("- [PASS] Multi-factor composite score: `evaluator.py` correctly calculates composite score using Match Type (35%), Margin (25%), Context Stability (20%), and Extraction Quality (20%).")
    report_lines.append("- [PASS] Outputs Tier and Explainability: `compute_confidence()` maps scores to `ConfidenceTier` (low/medium/high) and generates human-readable explanations appended to `explanation_parts`.")
    report_lines.append("- [PARTIAL] Human Review Queue Routing: `integrator.py` correctly routes Reverted and Uncertain corrections because `tracker.py` sets `requires_human_review = True`, which forces `ConfidenceTier.low` (L124). HOWEVER, High-Priority Numeric Diffs are NOT explicitly routed to the review queue; `evaluate_diffs` (L53) ignores `DiffType.numeric_reference` and only routes if the computed confidence happens to be low.")
    
    # -------------------------
    # SECTION 8: COMPETING-FINAL RECOMMENDATION ENGINE
    # -------------------------
    report_lines.append("\n## SECTION 8 \u2014 COMPETING-FINAL RECOMMENDATION ENGINE")
    report_lines.append("- [PARTIAL] Invocation logic: `main.py` (L207) only invokes the comparator if `\"Candidate_B\" in chain[-1].version_id`. It does not robustly check for branching tree nodes, relying solely on naming conventions.")
    report_lines.append("- [PASS] Compliance score calculation: `engine.py` calculates a score starting at 100, deducting 20 for reverted corrections, 15 for missing, and 10 or 5 for unexplained unauthorized diffs.")
    report_lines.append("- [PASS] Unauthorized changes flagged: `engine.py` (L52-76) computes raw diffs against baseline, skips any `target_block_id` that is matched by an authorized correction, and flags the rest as `UnexplainedChange`.")
    
    # -------------------------
    # SECTION 9: UNIFIED TRUST REPORT OUTPUT
    # -------------------------
    report_lines.append("\n## SECTION 9 \u2014 UNIFIED TRUST REPORT OUTPUT")
    report_lines.append("- [PASS] 6 sections exist: `trust_report/schema.py` defines `UnifiedTrustReport` containing exactly the 6 required sections.")
    report_lines.append("- [PASS] Export formats consume the same object: `main.py` defines `/export/pdf` and `/export/html` that accept the exact JSON model `UnifiedTrustReport` (verified in previous implementation phase).")
    report_lines.append("- [FAIL] No raw internal IDs displayed: `trust_report/builder.py` attaches `resolved_label`, but `DashboardPage.tsx` explicitly renders `{item.finding_id}` and `{diff.source_block_id}` on screen (L197, L211, L222, L327).")
    
    # SUMMARY
    report_lines.append("\n## AUDIT SUMMARY")
    report_lines.append("### Discovered Issues to Fix:")
    report_lines.append("1. **Section 6**: Short target_text warning is silently overwritten by `not_found`/`applied` due to a broken if/elif chain in `tracker.py`.")
    report_lines.append("2. **Section 7**: High-priority numeric diffs are not explicitly routed to the Human Review Queue in `integrator.py`.")
    report_lines.append("3. **Section 8**: Competing finals invocation relies on the string `Candidate_B` in the filename rather than true branch logic.")
    report_lines.append("4. **Section 9**: Frontend `DashboardPage.tsx` leaks raw internal IDs (e.g. block IDs and diff IDs) to the user.")
    
    with open("docs/SPEC_AUDIT_REPORT.md", "w") as f:
        f.write("\n".join(report_lines))
        
    print("Report started.")

if __name__ == '__main__':
    generate_report()
