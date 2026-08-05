from typing import List, Dict, Optional, Any
from models import DocumentModel
from correction_tracker.schema import CorrectionTrackingReport, CorrectionStatus, MatchType, CorrectionInput
from correction_tracker.matcher import evaluate_match
from diff_engine.schema import DiffType
from comparator.engine import compute_diffs
from .schema import Section7_VersionMatrix, VersionMatrixRow, VersionScoreInfo
from .version_score import calculate_version_score, evaluate_versions_and_rank

def generate_version_matrix(chain: List[DocumentModel], corrections_report: CorrectionTrackingReport) -> Section7_VersionMatrix:
    if not chain:
        return Section7_VersionMatrix(versions=[], rows=[], per_version_scores=[], rationale="")
        
    versions = [doc.version_id for doc in chain]
    baseline = chain[0]
    
    rows: List[VersionMatrixRow] = []
    
    # 1. Add Corrections
    for item in corrections_report.items:
        cells = {}
        confidences = {}
        
        c_input = CorrectionInput(id=item.correction_id, description=item.description, target_text=item.target_text)
        
        first_app_idx = -1
        if item.first_appeared_version:
            try:
                first_app_idx = versions.index(item.first_appeared_version)
            except ValueError:
                pass
                
        for idx, doc in enumerate(chain):
            match = evaluate_match(c_input, doc)
            vid = doc.version_id
            confidences[vid] = match.confidence_score
            
            # Reconstruct cell state
            is_present = match.match_type != MatchType.none and match.confidence_score >= 0.65
            is_uncertain = not is_present and match.confidence_score >= 0.40
            
            if len(item.target_text.strip()) <= 2:
                is_uncertain = True
                
            if first_app_idx == -1 or idx < first_app_idx:
                cells[vid] = "—"
            elif idx == first_app_idx:
                cells[vid] = "? Uncertain" if is_uncertain else "✓ Applied"
            else:
                # After first appearance
                if is_present:
                    cells[vid] = "? Uncertain" if is_uncertain else "✓ Retained"
                else:
                    cells[vid] = "✗ Reverted"
                    
        rows.append(VersionMatrixRow(
            row_id=item.correction_id,
            label=f"Correction: {item.description or item.target_text[:30]}",
            row_type="correction",
            cells=cells,
            confidence_per_cell=confidences
        ))
        
    # 2. Add Meaningful Content Changes (organically detected)
    # We compare every version to V1 (baseline) to find organic changes.
    # To prevent duplicate rows for the same change, we track by target block text.
    organic_changes_map = {}
    
    for doc in chain[1:]:
        diffs = compute_diffs(baseline, doc)
        for d in diffs:
            if d.diff_type in (DiffType.content_change, DiffType.added, DiffType.deleted, DiffType.relocated, DiffType.numeric_reference):
                # Is it already covered by a correction?
                # A simplistic check: if this diff targets a block that matched a correction, skip it.
                covered = False
                for row in rows:
                    if row.row_type == "correction":
                        # We would ideally check block ID, but we didn't save it in row.
                        # Since we re-evaluate match, we can just do a quick text inclusion check.
                        c_text = row.label.replace("Correction: ", "")
                        if d.after_text and c_text in d.after_text:
                            covered = True
                            break
                            
                if not covered:
                    # Group by what the change actually is
                    change_key = f"{d.source_block_id}_{d.after_text or d.before_text}"
                    if change_key not in organic_changes_map:
                        organic_changes_map[change_key] = {
                            "diff": d,
                            "versions_present": set()
                        }
                    organic_changes_map[change_key]["versions_present"].add(doc.version_id)
                    
    for i, (key, data) in enumerate(organic_changes_map.items()):
        d = data["diff"]
        v_present = data["versions_present"]
        
        cells = {baseline.version_id: "—"}
        confidences = {baseline.version_id: 1.0}
        
        for doc in chain[1:]:
            vid = doc.version_id
            if vid in v_present:
                cells[vid] = "✓ Applied"
                confidences[vid] = 1.0
            else:
                cells[vid] = "—"
                confidences[vid] = 0.0
                
        label = "Change"
        if d.diff_type == DiffType.added:
            label = f"Added: {d.after_text[:30] if d.after_text else ''}"
        elif d.diff_type == DiffType.deleted:
            label = f"Deleted: {d.before_text[:30]}"
        else:
            label = f"Modified: {d.before_text[:15] if d.before_text else ''} -> {d.after_text[:15] if d.after_text else ''}"
            
        rows.append(VersionMatrixRow(
            row_id=f"organic_{i}",
            label=label,
            row_type="change",
            cells=cells,
            confidence_per_cell=confidences
        ))
        
    # 3. Compute Per-Version Scores
    scores = []
    for doc in chain:
        vid = doc.version_id
        if vid == baseline.version_id:
            # Baseline is 100 by definition? Let's just calculate it.
            scores.append(VersionScoreInfo(
                version_id=vid,
                score=100.0,
                total_corrections=len(corrections_report.items),
                resolved_corrections=len(corrections_report.items),
                reverted_corrections=0,
                unexplained_changes=0
            ))
            continue
            
        resolved = 0
        reverted = 0
        total = 0
        for r in rows:
            if r.row_type == "correction":
                total += 1
                if r.cells.get(vid) in ("✓ Applied", "✓ Retained"):
                    resolved += 1
                elif r.cells.get(vid) == "✗ Reverted":
                    reverted += 1
                    
        unexplained = 0
        for r in rows:
            if r.row_type == "change" and r.cells.get(vid) == "✓ Applied":
                unexplained += 1
                
        score_val = calculate_version_score(
            version_id=vid,
            total_corrections=total,
            resolved_corrections=resolved,
            reverted_corrections=reverted,
            total_meaningful_diffs=len(organic_changes_map),
            unexplained_changes=unexplained
        )
        
        scores.append(VersionScoreInfo(
            version_id=vid,
            score=score_val,
            total_corrections=total,
            resolved_corrections=resolved,
            reverted_corrections=reverted,
            unexplained_changes=unexplained
        ))
        
    winner_id, rationale = evaluate_versions_and_rank(scores, baseline.version_id)
    
    return Section7_VersionMatrix(
        versions=versions,
        rows=rows,
        per_version_scores=scores,
        most_correct_version=winner_id,
        rationale=rationale
    )
