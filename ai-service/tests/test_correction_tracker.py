from correction_tracker.schema import CorrectionInput, CorrectionStatus, MatchType
from correction_tracker.matcher import evaluate_match
from correction_tracker.tracker import generate_report, track_correction
from correction_tracker.parser import parse_csv_corrections, parse_json_corrections
from models import DocumentModel, Block, PositionHint, SourceSpan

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

def test_exact_match():
    doc = make_doc("v1", ["The quick brown fox jumps over the lazy dog."])
    c = CorrectionInput(id="C1", description="desc", target_text="lazy dog")
    match = evaluate_match(c, doc)
    assert match.match_type == MatchType.exact
    assert match.confidence_score == 1.0

def test_fuzzy_match():
    doc = make_doc("v1", ["The quick brown fox jumps over the lazy dog."])
    c = CorrectionInput(id="C2", description="desc", target_text="lazy dog jumps over the quick fox")
    match = evaluate_match(c, doc)
    assert match.match_type == MatchType.fuzzy
    assert match.confidence_score >= 0.70

def test_tracker_lifecycle():
    d1 = make_doc("v1", ["Original text that looks nothing like the target."])
    d2 = make_doc("v2", ["This is the specific inserted correction phrase."])
    d3 = make_doc("v3", ["Goodbye world"])
    
    c = CorrectionInput(id="C1", description="", target_text="This is the specific inserted correction phrase.")
    item = track_correction(c, [d1, d2, d3])
    
    assert item.final_outcome == CorrectionStatus.reverted
    assert item.first_appeared_version == "v2"
    assert item.requires_human_review is True

def test_tracker_retained():
    d1 = make_doc("v1", ["Target phrase here"])
    d2 = make_doc("v2", ["Target phrase here"])
    d3 = make_doc("v3", ["Target phrase here"])
    
    c = CorrectionInput(id="C1", description="", target_text="Target phrase here")
    item = track_correction(c, [d1, d2, d3])
    
    assert item.final_outcome == CorrectionStatus.retained
    assert item.first_appeared_version == "v1"
    assert item.requires_human_review is False

def test_tracker_applied():
    d1 = make_doc("v1", ["Original phrase"])
    d2 = make_doc("v2", ["Target phrase here"])
    d3 = make_doc("v3", ["Target phrase here"])
    
    c = CorrectionInput(id="C1", description="", target_text="Target phrase here")
    item = track_correction(c, [d1, d2, d3])
    
    assert item.final_outcome == CorrectionStatus.applied
    assert item.first_appeared_version == "v2"

def test_parsers():
    csv_data = "id,description,target_text\nC1,desc1,target1\n"
    res = parse_csv_corrections(csv_data)
    assert len(res) == 1
    assert res[0].id == "C1"
    assert res[0].target_text == "target1"
    
    json_data = '{"corrections": [{"id": "C2", "target_text": "target2"}]}'
    res2 = parse_json_corrections(json_data)
    assert len(res2) == 1
    assert res2[0].id == "C2"
