# PublisherTrust AI: Editorial Trust Engine (ETE) Walkthrough

## 1. System Overview & Architecture

The Editorial Trust Engine (ETE) is a 6-phase pipeline designed to reconcile editorial modifications across disconnected final files (DOCX, PDF, IDML).

```text
[V1.docx] -> [V2.docx] -> [V3.pdf] -> [V4.idml (Candidate A/B)]
    |            |            |            |
    v            v            v            v
+---------------------------------------------------+
|               PHASE 1: EXTRACTION                 | (Normalizes DOCX, PDF, IDML into standard Blocks)
+---------------------------------------------------+
                          |
+---------------------------------------------------+
|              PHASE 2: DIFF ENGINE                 | (LCS Semantic Alignment, tracks Relocations)
+---------------------------------------------------+
                          |
+---------------------------------------------------+
|           PHASE 3: CORRECTION TRACKING            | (Matches intended fixes against the chain)
+---------------------------------------------------+
                          |
+---------------------------------------------------+
|          PHASE 4: CONFIDENCE SCORING              | (Rates matches High/Medium/Low. Flags exceptions)
+---------------------------------------------------+
                          |
+---------------------------------------------------+
|         PHASE 5: COMPETING FINAL COMPARATOR       | (Scores Candidate A vs B against the baseline V_N)
+---------------------------------------------------+
                          |
+---------------------------------------------------+
|           PHASE 6: TRUST REPORT OUTPUT            | (Generates JSON, HTML, Markdown, PDF Dashboards)
+---------------------------------------------------+
```

## 2. Feature-by-Feature Demonstration Guide

### Running the Demonstration Dataset
1. Navigate to `/ai-service/tests/fixtures/demo_set/`
2. Ensure you have run `generate_demo_set.py` to create the mock files (`V1` through `V4`, plus `corrections_list.json`).
3. Start the FastAPI backend: `cd ai-service && uvicorn main:app --reload`
4. Start the Vite React frontend: `cd frontend && npm run dev`

### Walkthrough Steps
1. **Upload Phase:** Open the frontend (`http://localhost:5173`). Drag and drop the generated `V1`, `V2`, `V3`, and `V4` files into the version chain slots. Click "Run Reconciliation Engine".
2. **Reconciliation:** An animated loading modal simulates the 6 backend phases working. 
3. **Review Dashboard:**
   - **Tab 1 (Chain Summary):** Validates the files processed. Note the yellow Extraction Warning indicating layout shifts detected in the V3 PDF.
   - **Tab 2 (Correction Timeline):** Shows that the "Fix date" correction was successfully traced through V2 but unexpectedly *Reverted* in Candidate B.
   - **Tab 3 (Meaningful Changes):** Notice how whitespace noise is suppressed, but the dangerous numeric shift ($10,000 -> $1,000) is flagged as a high-priority anomaly.
   - **Tab 4 (Recommendation):** Explains objectively why Candidate A scored higher (85) than Candidate B.
   - **Tab 5 (Human-Review Queue):** Correction C5 ("a") was too short to safely automate. It is caught by the Phase 4 safety net and placed in the review queue.
   - **Tab 6 (Audit Evidence):** Absolute character offsets are retained linking the report back to the source Phase 1 files for full traceability.

## 3. Verification Matrix

| Section | Requirement | Status | Implementation Proof |
|---------|-------------|--------|----------------------|
| 1 & 2   | Normalization & Ingestion | ✅ VERIFIED | `/normalize` handles DOCX, PDF, IDML. |
| 3 & 4   | Meaningful Diffing | ✅ VERIFIED | `/diff/chain` implements LCS, classifies semantic shifts. |
| 5 & 6   | Correction Tracking | ✅ VERIFIED | `/corrections/track` lifecycle tracking with 3-tier matcher. |
| 7       | Confidence Engine | ✅ VERIFIED | `/confidence/evaluate` catches `< 0.65` scores, routes to review. |
| 8       | Final Comparator | ✅ VERIFIED | `/compare/competing-finals` baseline differential logic. |
| 9       | Report Export | ✅ VERIFIED | `/report/generate` JSON, Markdown, HTML, PDF via xhtml2pdf. |
| 10      | Error Handling | ✅ VERIFIED | `.indd` rejected, short-term warnings enforced. |

## 4. Known Limitations & Non-Goals
* **IDML over INDD:** Raw binary InDesign (`.indd`) files are unsupported due to proprietary Adobe compression. Editors must export to `.idml`.
* **Text-Only PDF Scope:** Complex rasterized or image-heavy PDFs require external OCR engines which are out of scope for the current fast extraction module.
* **Short-Term Ambiguity:** The system is explicitly designed *not* to guess on 1-2 character corrections (e.g. "a", "of"), intentionally throwing them into the Human Review queue rather than risking false positives.
