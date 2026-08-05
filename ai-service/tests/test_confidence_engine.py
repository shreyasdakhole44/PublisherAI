from confidence_engine.schema import ConfidenceTier, ConfidenceEvaluateRequest
from confidence_engine.evaluator import compute_confidence
from confidence_engine.integrator import integrate_and_evaluate
from models import DocumentModel, Block, PositionHint, SourceSpan
from diff_engine.schema import ChainDiffReport, BlockDiffResult, DiffType
from correction_tracker.schema import CorrectionTrackingReport, CorrectionReportItem, CorrectionStatus, VersionMatch, MatchType

def test_formula_exact_clean():
    conf = compute_confidence(1.0, 1.0, 1.0, 1.0)
    assert conf.composite_score == 1.0
    assert conf.tier == ConfidenceTier.high

def test_formula_warnings():
    conf = compute_confidence(1.0, 1.0, 1.0, 0.5)
    assert conf.composite_score == 0.90
    assert conf.tier == ConfidenceTier.high
    assert conf.signal_breakdown.extraction_quality == 0.5

def test_formula_weak_semantic():
    conf = compute_confidence(0.5, 0.0, 0.5, 1.0)
    assert conf.composite_score < 0.65
    assert conf.tier == ConfidenceTier.low

def make_dummy_eval_request():
    b1 = Block(
        block_id="b1",
        type="paragraph",
        text="Hello",
        position_hint=PositionHint(chapter=1, order_index=0),
        source_span=SourceSpan(file="f", para_index=0)
    )
    doc = DocumentModel(version_id="v1", blocks=[b1], extraction_warnings=[])
    
    diff_report = ChainDiffReport(
        chain_id="ch1",
        version_pair_diffs={},
        total_meaningful_diffs=0,
        suppressed_layout_diffs=0,
        high_priority_numeric_diffs=0
    )
    
    corr_report = CorrectionTrackingReport(
        chain_id="ch1",
        total_corrections=1,
        applied_count=0,
        retained_count=0,
        reverted_count=0,
        not_found_count=0,
        uncertain_count=1,
        items=[
            CorrectionReportItem(
                correction_id="C1",
                description="desc",
                target_text="tgt",
                final_outcome=CorrectionStatus.uncertain,
                version_history=[
                    VersionMatch(
                        version_id="v1",
                        matched_block_id="b1",
                        match_type=MatchType.semantic,
                        confidence_score=0.65
                    )
                ],
                requires_human_review=True,
                review_reason="Borderline"
            )
        ]
    )
    
    return ConfidenceEvaluateRequest(
        diff_report=diff_report,
        correction_report=corr_report,
        document_chain=[doc]
    )

def test_integration_human_review_queue():
    req = make_dummy_eval_request()
    report = integrate_and_evaluate(req)
    
    assert report.total_findings == 1
    assert report.low_confidence_count == 1
    assert len(report.human_review_queue) == 1
    
    finding = report.human_review_queue[0]
    assert finding.requires_human_review is True
    assert finding.confidence.tier == ConfidenceTier.low
