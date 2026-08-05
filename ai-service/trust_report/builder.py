import uuid
import datetime
from typing import List, Dict, Any
from .schema import (
    ReportGenerationRequest, UnifiedTrustReport,
    Section1_VersionChainSummary, Section2_CorrectionTimeline,
    Section3_MeaningfulChangeSummary, Section4_FinalFileRecommendation,
    Section5_HumanReviewQueue, Section6_EvidenceAndConfidence
)
from diff_engine.schema import DiffType
from correction_tracker.schema import CorrectionStatus
from confidence_engine.schema import ConfidenceTier

def build_trust_report(req: ReportGenerationRequest) -> UnifiedTrustReport:
    files_in_seq = []
    warnings = []
    for i, doc in enumerate(req.document_chain):
        files_in_seq.append({
            "order_index": str(i),
            "file_name": getattr(doc, 'filename', doc.version_id),
            "file_type": "unknown",
            "version_id": doc.version_id,
            "label": f"V{i+1}"
        })
        if doc.extraction_warnings:
            warnings.extend(doc.extraction_warnings)
            
    s1 = Section1_VersionChainSummary(
        files_in_sequence=files_in_seq,
        minimum_chain_met=len(req.document_chain) >= 2,
        extraction_warnings=warnings
    )
    
    cr = req.correction_report
    s2 = Section2_CorrectionTimeline(
        total_corrections=cr.total_corrections,
        summary_counts={
            "applied": cr.applied_count,
            "retained": cr.retained_count,
            "reverted": cr.reverted_count,
            "missing": cr.not_found_count,
            "uncertain": cr.uncertain_count
        },
        timeline_items=cr.items
    )
    
    dr = req.diff_report
    high_numeric = []
    content_changes = []
    relocated = []
    
    for pair_key, results in dr.version_pair_diffs.items():
        for res in results:
            if res.diff_type == DiffType.numeric_reference:
                high_numeric.append(res)
            elif res.diff_type in (DiffType.content_change, DiffType.added, DiffType.deleted):
                content_changes.append(res)
            elif res.diff_type == DiffType.relocated:
                relocated.append(res)
                
    s3 = Section3_MeaningfulChangeSummary(
        total_meaningful_diffs=dr.total_meaningful_diffs,
        suppressed_layout_diffs=dr.suppressed_layout_diffs,
        high_priority_numeric_diffs=high_numeric,
        content_changes=content_changes,
        relocated_blocks=relocated
    )
    
    if req.comparator_report:
        c_rep = req.comparator_report
        s4 = Section4_FinalFileRecommendation(
            competing_finals_analyzed=True,
            recommended_candidate=c_rep.recommendation.preferred_candidate,
            compliance_score=c_rep.recommendation.confidence_score * 100,
            headline_summary=c_rep.recommendation.headline_summary,
            reasoning_bullets=c_rep.recommendation.detailed_reasoning,
            candidate_a=c_rep.candidate_a_assessment.model_dump(),
            candidate_b=c_rep.candidate_b_assessment.model_dump()
        )
    else:
        s4 = Section4_FinalFileRecommendation(
            competing_finals_analyzed=False,
            headline_summary="Single final version chain. No competing candidates analyzed.",
            reasoning_bullets=[]
        )
        
    conf_rep = req.confidence_report
    
    for finding in conf_rep.human_review_queue:
        if finding.finding_type == 'correction_match':
            corr_item = next((c for c in cr.items if c.correction_id == finding.finding_id), None)
            if corr_item:
                finding.resolved_label = f"Correction: {corr_item.description}"
            else:
                finding.resolved_label = f"Correction ID: {finding.finding_id}"
        elif finding.finding_type == 'diff':
            finding.resolved_label = "Unexplained Document Change"
            
    s5 = Section5_HumanReviewQueue(
        requires_human_attention=len(conf_rep.human_review_queue) > 0,
        pending_items_count=len(conf_rep.human_review_queue),
        queue_items=conf_rep.human_review_queue
    )
    
    audit_trail = []
    for f in conf_rep.findings:
        audit_trail.append({
            "finding_id": f.finding_id,
            "type": f.finding_type,
            "confidence_score": f.confidence.composite_score,
            "tier": f.confidence.tier.value,
            "explanation": f.confidence.explanation,
            "source_version": f.source_version_id
        })
        
    s6 = Section6_EvidenceAndConfidence(
        audit_trail=audit_trail
    )
    
    return UnifiedTrustReport(
        report_id=str(uuid.uuid4()),
        chain_id=conf_rep.chain_id,
        generated_at=datetime.datetime.now(datetime.UTC).isoformat(),
        section_1_summary=s1,
        section_2_corrections=s2,
        section_3_meaningful_changes=s3,
        section_4_recommendation=s4,
        section_5_review_queue=s5,
        section_6_evidence=s6,
        section_7_version_matrix=req.version_matrix_report,
        section_8_layout_formatting=req.layout_diff_report
    )
