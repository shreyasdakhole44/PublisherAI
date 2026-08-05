from models import DocumentModel, Block, PositionHint, SourceSpan
from correction_tracker.schema import CorrectionTrackingReport, CorrectionReportItem, CorrectionStatus
from comparator.schema import CompareRequest
from comparator.engine import compare_finals

def make_doc(version: str, texts: list[str]) -> DocumentModel:
    blocks = []
    for i, t in enumerate(texts):
        blocks.append(Block(
            block_id=f"b{i:04d}",
            type="paragraph",
            text=t,
            position_hint=PositionHint(chapter=1, order_index=i),
            source_span=SourceSpan(file="f", para_index=i)
        ))
    return DocumentModel(version_id=version, blocks=blocks, extraction_warnings=[])

def test_comparator_compliance_missing_reverted():
    baseline = make_doc("v_n", ["Paragraph one.", "Paragraph two applied.", "Paragraph three."])
    cand_a = make_doc("A", ["Paragraph one.", "Paragraph two applied.", "Paragraph three.", "Unauthorized four."])
    cand_b = make_doc("B", ["Paragraph one changed.", "Paragraph two.", "Paragraph three."])
    
    rep = CorrectionTrackingReport(
        chain_id="chain1",
        total_corrections=2,
        applied_count=1,
        retained_count=0,
        reverted_count=0,
        not_found_count=1,
        uncertain_count=0,
        items=[
            CorrectionReportItem(
                correction_id="C1",
                description="desc",
                target_text="Paragraph one changed.",
                final_outcome=CorrectionStatus.not_found,
                version_history=[],
                requires_human_review=False
            ),
            CorrectionReportItem(
                correction_id="C2",
                description="desc",
                target_text="Paragraph two applied.",
                final_outcome=CorrectionStatus.applied,
                version_history=[],
                requires_human_review=False
            )
        ]
    )
    
    req = CompareRequest(
        candidate_a=cand_a,
        candidate_b=cand_b,
        baseline_document=baseline,
        corrections_report=rep
    )
    
    result = compare_finals(req)
    
    assert "C1" in result.candidate_a_assessment.missing_corrections
    assert len(result.candidate_a_assessment.unexplained_changes) == 1
    assert result.candidate_a_assessment.score == 80.0
    
    assert "C2" in result.candidate_b_assessment.reverted_corrections
    assert result.candidate_b_assessment.score == 75.0
    
    assert result.recommendation.preferred_candidate == "Candidate_A"
