import uuid
from typing import List, Dict, Set
from models import DocumentModel
from diff_engine.alignment import align_and_detect_relocations
from diff_engine.semantic import classify_pair
from diff_engine.schema import DiffType, SeverityLevel
from correction_tracker.matcher import evaluate_match
from correction_tracker.schema import CorrectionTrackingReport, CorrectionStatus, MatchType, CorrectionInput
from .schema import CompareRequest, CompetingFinalsReport, CandidateAssessment, UnexplainedChange, ComparatorRecommendation

def compute_diffs(v1: DocumentModel, v2: DocumentModel):
    aligned = align_and_detect_relocations(v1.blocks, v2.blocks)
    results = []
    for b1, b2, is_relocated in aligned:
        res = classify_pair(v1.version_id, v2.version_id, b1, b2, is_relocated)
        if res.diff_type not in (DiffType.unmodified, DiffType.layout_only):
            results.append(res)
    return results

def assess_candidate(candidate_id: str, candidate_doc: DocumentModel, baseline_doc: DocumentModel, corrections_report: CorrectionTrackingReport) -> CandidateAssessment:
    missing = []
    reverted = []
    unexplained = []
    
    score = 100.0
    matched_blocks = set()
    
    for item in corrections_report.items:
        # Reconstruct CorrectionInput to use evaluate_match
        c_input = CorrectionInput(
            id=item.correction_id,
            description=item.description,
            target_text=item.target_text
        )
        match = evaluate_match(c_input, candidate_doc)
        
        is_present = match.match_type != MatchType.none and match.confidence_score >= 0.65
        
        if is_present:
            if match.matched_block_id:
                matched_blocks.add(match.matched_block_id)
        else:
            was_applied = item.final_outcome in (CorrectionStatus.applied, CorrectionStatus.retained)
            if was_applied:
                reverted.append(item.correction_id)
                score -= 20.0
            else:
                missing.append(item.correction_id)
                score -= 15.0
                
    diffs = compute_diffs(baseline_doc, candidate_doc)
    for d in diffs:
        if d.target_block_id and d.target_block_id in matched_blocks:
            continue
            
        sev = "medium"
        deduction = 5.0
        
        if d.diff_type == DiffType.numeric_reference:
            sev = "high"
            deduction = 10.0
            
        if d.diff_type == DiffType.deleted:
            sev = "high"
            deduction = 10.0
            
        score -= deduction
        
        unexplained.append(UnexplainedChange(
            change_id=d.diff_id,
            block_id_candidate_a=d.target_block_id if candidate_id == "Candidate_A" else None,
            block_id_candidate_b=d.target_block_id if candidate_id == "Candidate_B" else None,
            diff_type=d.diff_type,
            description=f"Unauthorized change of type {d.diff_type} detected.",
            severity=sev
        ))
        
    return CandidateAssessment(
        candidate_id=candidate_id,
        filename=candidate_doc.version_id,
        missing_corrections=missing,
        reverted_corrections=reverted,
        unexplained_changes=unexplained,
        score=score
    )

def compare_finals(req: CompareRequest) -> CompetingFinalsReport:
    a_assess = assess_candidate("Candidate_A", req.candidate_a, req.baseline_document, req.corrections_report)
    b_assess = assess_candidate("Candidate_B", req.candidate_b, req.baseline_document, req.corrections_report)
    
    direct_diffs = compute_diffs(req.candidate_a, req.candidate_b)
    
    reasons = []
    if a_assess.score > b_assess.score:
        pref = "Candidate_A"
        headline = f"Candidate A is recommended over Candidate B (Score: {a_assess.score} vs {b_assess.score})."
    elif b_assess.score > a_assess.score:
        pref = "Candidate_B"
        headline = f"Candidate B is recommended over Candidate A (Score: {b_assess.score} vs {a_assess.score})."
    else:
        pref = "Candidate_A"
        headline = f"Both candidates scored {a_assess.score}. Candidate A selected by default."
        
    reasons.append(f"Candidate A missing {len(a_assess.missing_corrections)} corrections, reverted {len(a_assess.reverted_corrections)}, and has {len(a_assess.unexplained_changes)} unexplained changes.")
    reasons.append(f"Candidate B missing {len(b_assess.missing_corrections)} corrections, reverted {len(b_assess.reverted_corrections)}, and has {len(b_assess.unexplained_changes)} unexplained changes.")
    
    return CompetingFinalsReport(
        chain_id=str(uuid.uuid4()),
        candidate_a_assessment=a_assess,
        candidate_b_assessment=b_assess,
        direct_diff_count=len(direct_diffs),
        recommendation=ComparatorRecommendation(
            preferred_candidate=pref,
            confidence_score=max(0.0, max(a_assess.score, b_assess.score) / 100.0),
            headline_summary=headline,
            detailed_reasoning=reasons
        )
    )
