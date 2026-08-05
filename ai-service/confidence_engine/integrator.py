import uuid
from typing import List, Dict, Optional, Any
from models import DocumentModel
from diff_engine.schema import ChainDiffReport, BlockDiffResult, DiffType
from correction_tracker.schema import CorrectionTrackingReport, CorrectionReportItem, MatchType, VersionMatch
from .schema import ConfidenceEvaluateRequest, EvaluatedFinding, AuditConfidenceReport, ConfidenceTier, ConfidenceScore
from .evaluator import compute_confidence

def get_extraction_quality(doc: DocumentModel) -> float:
    if doc.extraction_warnings:
        return 0.5
    return 1.0

def get_context_stability(block_id: Optional[str], doc: DocumentModel, diff_report: ChainDiffReport, v_id: str) -> float:
    if not block_id:
        return 0.0
    
    idx = -1
    for i, b in enumerate(doc.blocks):
        if b.block_id == block_id:
            idx = i
            break
            
    if idx == -1:
        return 0.0
        
    neighbors_to_check = []
    if idx > 0:
        neighbors_to_check.append(doc.blocks[idx-1].block_id)
    if idx < len(doc.blocks) - 1:
        neighbors_to_check.append(doc.blocks[idx+1].block_id)
        
    if not neighbors_to_check:
        return 1.0
        
    stable_count = 0
    unmodified_blocks = set()
    for pair_key, results in diff_report.version_pair_diffs.items():
        if v_id in pair_key:
            for res in results:
                if res.diff_type == DiffType.unmodified:
                    if res.source_block_id:
                        unmodified_blocks.add(res.source_block_id)
                    if res.target_block_id:
                        unmodified_blocks.add(res.target_block_id)
                    
    for n_id in neighbors_to_check:
        if n_id in unmodified_blocks:
            stable_count += 1
            
    return stable_count / len(neighbors_to_check)

def evaluate_diffs(diff_report: ChainDiffReport, chain: List[DocumentModel]) -> List[EvaluatedFinding]:
    findings = []
    docs_by_v = {d.version_id: d for d in chain}
    
    for pair_key, results in diff_report.version_pair_diffs.items():
        for res in results:
            if res.diff_type in (DiffType.unmodified, DiffType.layout_only):
                continue
                
            doc = docs_by_v.get(res.source_version_id) or docs_by_v.get(res.target_version_id)
            if not doc:
                continue
                
            q_ext = get_extraction_quality(doc)
            c_stab = get_context_stability(res.source_block_id or res.target_block_id, doc, diff_report, doc.version_id)
            
            w_match = 1.0
            s_margin = 1.0
            
            conf = compute_confidence(w_match, s_margin, c_stab, q_ext)
            
            f = EvaluatedFinding(
                finding_id=res.diff_id,
                finding_type="diff",
                source_version_id=res.source_version_id or "",
                target_version_id=res.target_version_id,
                confidence=conf,
                requires_human_review=conf.tier == ConfidenceTier.low,
                routing_reason=conf.explanation if conf.tier == ConfidenceTier.low else None,
                raw_finding=res.model_dump()
            )
            findings.append(f)
            
    return findings

def evaluate_corrections(corr_report: CorrectionTrackingReport, diff_report: ChainDiffReport, chain: List[DocumentModel]) -> List[EvaluatedFinding]:
    findings = []
    docs_by_v = {d.version_id: d for d in chain}
    
    for item in corr_report.items:
        best_match = None
        for m in item.version_history:
            if m.match_type != MatchType.none:
                best_match = m
                break
                
        if not best_match:
            continue
            
        doc = docs_by_v.get(best_match.version_id)
        if not doc:
            continue
            
        q_ext = get_extraction_quality(doc)
        c_stab = get_context_stability(best_match.matched_block_id, doc, diff_report, doc.version_id)
        
        w_match = 0.0
        s_margin = 0.0
        
        if best_match.match_type == MatchType.exact:
            w_match = 1.0
            s_margin = 1.0
        elif best_match.match_type == MatchType.fuzzy:
            w_match = 0.75
            s_margin = max(0.0, min(1.0, (best_match.confidence_score - 0.70) / (1.0 - 0.70)))
        elif best_match.match_type == MatchType.semantic:
            w_match = 0.50
            s_margin = max(0.0, min(1.0, (best_match.confidence_score - 0.65) / (1.0 - 0.65)))
            
        conf = compute_confidence(w_match, s_margin, c_stab, q_ext)
        
        if item.requires_human_review:
            conf.tier = ConfidenceTier.low
            conf.explanation = item.review_reason or "Routed to review by Tracker Engine."
            
        f = EvaluatedFinding(
            finding_id=item.correction_id,
            finding_type="correction_match",
            source_version_id=best_match.version_id,
            target_version_id=None,
            confidence=conf,
            requires_human_review=conf.tier == ConfidenceTier.low,
            routing_reason=conf.explanation if conf.tier == ConfidenceTier.low else None,
            raw_finding=item.model_dump()
        )
        findings.append(f)
        
    return findings

def integrate_and_evaluate(req: ConfidenceEvaluateRequest) -> AuditConfidenceReport:
    diff_findings = evaluate_diffs(req.diff_report, req.document_chain)
    corr_findings = evaluate_corrections(req.correction_report, req.diff_report, req.document_chain)
    
    all_findings = diff_findings + corr_findings
    
    high = 0
    medium = 0
    low = 0
    queue = []
    
    for f in all_findings:
        if f.confidence.tier == ConfidenceTier.high:
            high += 1
        elif f.confidence.tier == ConfidenceTier.medium:
            medium += 1
        else:
            low += 1
            queue.append(f)
            
    return AuditConfidenceReport(
        chain_id=str(uuid.uuid4()),
        total_findings=len(all_findings),
        high_confidence_count=high,
        medium_confidence_count=medium,
        low_confidence_count=low,
        human_review_queue=queue,
        findings=all_findings
    )
