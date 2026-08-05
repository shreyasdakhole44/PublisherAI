from typing import List
from models import DocumentModel
from .schema import CorrectionInput, CorrectionReportItem, CorrectionStatus, MatchType, CorrectionTrackingReport
from .matcher import evaluate_match
import uuid

def track_correction(correction: CorrectionInput, chain: List[DocumentModel]) -> CorrectionReportItem:
    history = []
    
    first_appeared = None
    present_in_final = False
    has_uncertain = False
    
    for i, doc in enumerate(chain):
        match = evaluate_match(correction, doc)
        history.append(match)
        
        is_present = match.match_type != MatchType.none
        
        if is_present and first_appeared is None:
            first_appeared = doc.version_id
            
        if not is_present and match.confidence_score >= 0.40:
            has_uncertain = True
            
        if i == len(chain) - 1:
            present_in_final = is_present
            
    if len(correction.target_text.strip()) <= 2:
        status = CorrectionStatus.uncertain
        req_review = True
        reason = "Correction target text is too short (<= 2 characters), risking false positives. Human review required."
            
    if has_uncertain:
        status = CorrectionStatus.uncertain
        req_review = True
        reason = "Borderline match score detected in chain. Human review recommended."
    elif first_appeared is None:
        status = CorrectionStatus.not_found
        req_review = False
        reason = None
    elif present_in_final:
        if first_appeared == chain[0].version_id:
            status = CorrectionStatus.retained
        else:
            status = CorrectionStatus.applied
        req_review = False
        reason = None
    else:
        status = CorrectionStatus.reverted
        req_review = True
        reason = f"Correction appeared in {first_appeared} but was reverted or missing by {chain[-1].version_id}."
        
    return CorrectionReportItem(
        correction_id=correction.id,
        description=correction.description,
        target_text=correction.target_text,
        first_appeared_version=first_appeared,
        final_outcome=status,
        version_history=history,
        requires_human_review=req_review,
        review_reason=reason
    )

def generate_report(corrections: List[CorrectionInput], chain: List[DocumentModel]) -> CorrectionTrackingReport:
    items = []
    
    counts = {
        CorrectionStatus.not_found: 0,
        CorrectionStatus.applied: 0,
        CorrectionStatus.retained: 0,
        CorrectionStatus.reverted: 0,
        CorrectionStatus.uncertain: 0
    }
    
    for correction in corrections:
        item = track_correction(correction, chain)
        items.append(item)
        counts[item.final_outcome] += 1
        
    return CorrectionTrackingReport(
        chain_id=str(uuid.uuid4()),
        total_corrections=len(corrections),
        applied_count=counts[CorrectionStatus.applied],
        retained_count=counts[CorrectionStatus.retained],
        reverted_count=counts[CorrectionStatus.reverted],
        not_found_count=counts[CorrectionStatus.not_found],
        uncertain_count=counts[CorrectionStatus.uncertain],
        items=items
    )
