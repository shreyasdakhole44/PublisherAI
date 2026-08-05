from trust_report.schema import ReportGenerationRequest
from trust_report.builder import build_trust_report
from trust_report.generators import generate_json, generate_markdown, generate_html, generate_pdf
from models import DocumentModel, Block, PositionHint, SourceSpan
from diff_engine.schema import ChainDiffReport
from correction_tracker.schema import CorrectionTrackingReport
from confidence_engine.schema import AuditConfidenceReport, EvaluatedFinding, ConfidenceScore, ConfidenceTier, SignalFactors
import json

def test_report_builder():
    doc = DocumentModel(
        version_id="v1",
        blocks=[],
        extraction_warnings=["warning: test"]
    )
    
    diff_report = ChainDiffReport(
        chain_id="ch1",
        version_pair_diffs={},
        total_meaningful_diffs=0,
        suppressed_layout_diffs=0,
        high_priority_numeric_diffs=0
    )
    
    corr_report = CorrectionTrackingReport(
        chain_id="ch1",
        total_corrections=0,
        applied_count=0,
        retained_count=0,
        reverted_count=0,
        not_found_count=0,
        uncertain_count=0,
        items=[]
    )
    
    conf_report = AuditConfidenceReport(
        chain_id="ch1",
        total_findings=1,
        high_confidence_count=0,
        medium_confidence_count=0,
        low_confidence_count=1,
        human_review_queue=[
            EvaluatedFinding(
                finding_id="f1",
                finding_type="diff",
                source_version_id="v1",
                confidence=ConfidenceScore(
                    composite_score=0.5,
                    tier=ConfidenceTier.low,
                    signal_breakdown=SignalFactors(match_type_weight=1.0, similarity_margin=1.0, context_stability=1.0, extraction_quality=1.0),
                    explanation="test"
                ),
                requires_human_review=True,
                routing_reason="test",
                raw_finding={}
            )
        ],
        findings=[]
    )
    
    req = ReportGenerationRequest(
        document_chain=[doc],
        diff_report=diff_report,
        correction_report=corr_report,
        confidence_report=conf_report
    )
    
    rep = build_trust_report(req)
    
    assert len(rep.section_1_summary.extraction_warnings) == 1
    assert rep.section_5_review_queue.requires_human_attention is True
    assert len(rep.section_5_review_queue.queue_items) == 1
    
    js = generate_json(rep)
    assert json.loads(js)
    
    md = generate_markdown(rep)
    assert "Section 5: Human Review Queue" in md
    
    html = generate_html(rep)
    assert "<html>" in html
    
    pdf_bytes = generate_pdf(rep)
    assert len(pdf_bytes) > 0
