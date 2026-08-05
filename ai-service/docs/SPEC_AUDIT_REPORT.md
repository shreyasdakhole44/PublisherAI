# SPECIFICATION AUDIT REPORT

## SECTION 3 — PIPELINE STAGES
- [PASS] 1. Ingestion & Normalization: Distinct call to extractor.extract() and run_normalization_pipeline() in main.py (L190-202).
- [PASS] 2. Content Segmentation + Layout-noise Stripping: Distinct call inside run_normalization_pipeline() located in normalization/pipeline.py.
- [PASS] 3. Pairwise Version Diff Engine: Distinct call to diff_chain() in main.py (L211). Consumes DocumentModel output.
- [PASS] 4. Correction Tracker: Distinct call to generate_report() in main.py (L213). Consumes DocumentModel output.
- [PASS] 5. Confidence & Evidence Layer: Distinct call to integrate_and_evaluate() in main.py (L220). Consumes Diff and Correction reports.
- [PASS] 6. Competing-Final Comparator: Distinct call to compare_finals() in main.py (L232). Consumes DocumentModel and Correction reports.
- [PASS] 7. Trust Report Generator: Distinct call to build_trust_report() in main.py (L241). Consumes all previous outputs.

## SECTION 4 — INGESTION & NORMALIZATION
- [PASS] DOCX parsing: tested with `create_complex_docx.py` and `test_docx.py`. Output correctly extracts tables (`table_cell`), comments (in metadata), and tracked changes (inserts/deletes mapped and returned as warnings).
- [PASS] PDF parsing: `pdf_extractor.py` clusters by X coordinate (`col_bucket = round(x0 / 50) * 50`), and sorts top-to-bottom within columns (`lambda x: x[1]`), avoiding raw stream order.
- [PASS] EPUB parsing: `epub_extractor.py` reads OPF to extract spine (`soup.find("spine").find_all("itemref")`) and process files in reading order. Strips class and style attributes (`tag.attrs = {k: v for k, v in tag.attrs.items() if k not in ['style', 'class']}`).
- [PASS] INDD rejection: `main.py` L187 explicitly checks for `.indd` and throws HTTP 400 'Raw .indd files are not supported. Use .idml'. `InddExtractor` accepts IDML.
- [PASS] Output Schema matches DocumentModel: `Block` has `block_id`, `type`, `text`, `position_hint` (with `chapter`, `order_index`), and `source_span` (with `file`, `para_index`). (Verified in `models.py` L19-35).
- [PASS] Normalization discards hyphenation artifacts: 'Th-
is is a test 123' -> 'This is a test 123'
- [PASS] Normalization does NOT discard numbers: 'This is a test 123' retains '123'

## SECTION 5 — MEANINGFUL VERSION COMPARISON
- [PASS] Structural alignment: `diff_engine/alignment.py` uses `difflib.SequenceMatcher` (which implements LCS) over block fingerprints, followed by Jaccard similarity for unaligned blocks.
- [PASS] Relocation detection works: Tested with `test_diff.py` where delta > 2. Blocks C and D moved by 8 positions were correctly classified as `DiffType.relocated` (Relocated: True) instead of add+delete pairs.
- [PASS] Layout-only suppressed: `semantic.py` defines `is_layout_only()` filtering whitespace/punctuation. If true, outputs `DiffType.layout_only`. `trust_report/builder.py` (L52-59) explicitly filters these out from `Section3_MeaningfulChangeSummary`, confirming suppression.
- [PASS] Numeric/reference high priority: `semantic.py` uses `NUMERIC_REGEX` and if matched, classifies as `DiffType.numeric_reference` with `SeverityLevel.high`.
- [PASS] Output completeness: `semantic.py` populates `source_file` (via `source_version_id`), `source_block_id`, `before_text`, `after_text`, and `diff_type` on all `BlockDiffResult`s unconditionally.

## SECTION 6 — CORRECTION TRACKING
- [PASS] Accepts corrections list in documented format: `CorrectionInput` matches `id`, `description`, `target_text`, and `context_hint` (verified in `correction_tracker/schema.py`).
- [PASS] Exact/Fuzzy/Semantic works: `matcher.py` (L28, L41, L69) attempts exact, then fuzzy (>0.7 coverage), then semantic (TF-IDF cosine similarity >= 0.65). Semantic is ONLY invoked if exact/fuzzy fail (due to early returns).
- [PASS] All 5 states reachable: `tracker.py` computes `Not found`, `Applied`, `Retained`, `Reverted`, and `Uncertain`.
- [MISSING] Short/generic correction target_text warning: `tracker.py` L29 sets `status = CorrectionStatus.uncertain` for short text, but L38-49 immediately overwrites it with `not_found`, `applied`, or `retained` because the `if/elif` chain is broken (missing `elif` linking the blocks). This silently returns matches instead of a warning.

## SECTION 7 — CONFIDENCE & EVIDENCE EVALUATION
- [PASS] Multi-factor composite score: `evaluator.py` correctly calculates composite score using Match Type (35%), Margin (25%), Context Stability (20%), and Extraction Quality (20%).
- [PASS] Outputs Tier and Explainability: `compute_confidence()` maps scores to `ConfidenceTier` (low/medium/high) and generates human-readable explanations appended to `explanation_parts`.
- [PARTIAL] Human Review Queue Routing: `integrator.py` correctly routes Reverted and Uncertain corrections because `tracker.py` sets `requires_human_review = True`, which forces `ConfidenceTier.low` (L124). HOWEVER, High-Priority Numeric Diffs are NOT explicitly routed to the review queue; `evaluate_diffs` (L53) ignores `DiffType.numeric_reference` and only routes if the computed confidence happens to be low.

## SECTION 8 — COMPETING-FINAL RECOMMENDATION ENGINE
- [PARTIAL] Invocation logic: `main.py` (L207) only invokes the comparator if `"Candidate_B" in chain[-1].version_id`. It does not robustly check for branching tree nodes, relying solely on naming conventions.
- [PASS] Compliance score calculation: `engine.py` calculates a score starting at 100, deducting 20 for reverted corrections, 15 for missing, and 10 or 5 for unexplained unauthorized diffs.
- [PASS] Unauthorized changes flagged: `engine.py` (L52-76) computes raw diffs against baseline, skips any `target_block_id` that is matched by an authorized correction, and flags the rest as `UnexplainedChange`.

## SECTION 9 — UNIFIED TRUST REPORT OUTPUT
- [PASS] 6 sections exist: `trust_report/schema.py` defines `UnifiedTrustReport` containing exactly the 6 required sections.
- [PASS] Export formats consume the same object: `main.py` defines `/export/pdf` and `/export/html` that accept the exact JSON model `UnifiedTrustReport` (verified in previous implementation phase).
- [FAIL] No raw internal IDs displayed: `trust_report/builder.py` attaches `resolved_label`, but `DashboardPage.tsx` explicitly renders `{item.finding_id}` and `{diff.source_block_id}` on screen (L197, L211, L222, L327).

## AUDIT SUMMARY
### Discovered Issues to Fix:
1. **Section 6**: Short target_text warning is silently overwritten by `not_found`/`applied` due to a broken if/elif chain in `tracker.py`.
2. **Section 7**: High-priority numeric diffs are not explicitly routed to the Human Review Queue in `integrator.py`.
3. **Section 8**: Competing finals invocation relies on the string `Candidate_B` in the filename rather than true branch logic.
4. **Section 9**: Frontend `DashboardPage.tsx` leaks raw internal IDs (e.g. block IDs and diff IDs) to the user.