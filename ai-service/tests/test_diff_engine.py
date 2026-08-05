from models import Block, PositionHint, SourceSpan, DocumentModel
from diff_engine.schema import DiffType, SeverityLevel, ChainDiffRequest
from diff_engine.alignment import align_and_detect_relocations
from diff_engine.semantic import classify_pair
from main import diff_chain

def make_block(id_num: int, text: str, order: int) -> Block:
    return Block(
        block_id=f"b{id_num:04d}",
        type="paragraph",
        text=text,
        position_hint=PositionHint(chapter=1, order_index=order),
        source_span=SourceSpan(file="test.docx", para_index=order)
    )

def test_relocation():
    b1_a = make_block(1, "Alpha block text here.", 0)
    b1_b = make_block(2, "Beta block text here, this will move.", 1)
    b1_c = make_block(3, "Gamma block text here.", 2)
    b1_d = make_block(4, "Delta block text here.", 3)
    b1_e = make_block(5, "Epsilon text.", 4)
    
    b2_a = make_block(1, "Alpha block text here.", 0)
    b2_c = make_block(3, "Gamma block text here.", 1)
    b2_d = make_block(4, "Delta block text here.", 2)
    b2_e = make_block(5, "Epsilon text.", 3)
    b2_b = make_block(2, "Beta block text here, this will move.", 4)
    
    v1_blocks = [b1_a, b1_b, b1_c, b1_d, b1_e]
    v2_blocks = [b2_a, b2_c, b2_d, b2_e, b2_b]
    
    aligned = align_and_detect_relocations(v1_blocks, v2_blocks)
    
    relocated = [pair for pair in aligned if pair[2] is True]
    assert len(relocated) == 1
    assert relocated[0][0].block_id == "b0002"
    assert relocated[0][1].block_id == "b0002"

def test_semantic_classification():
    base = "This is a sufficiently long text to ensure similarity stays above threshold for 2024."
    b1 = make_block(1, base, 0)
    b2_numeric = make_block(1, base.replace("2024", "2026"), 0)
    b2_layout = make_block(1, base.replace("long", "long  "), 0)
    b2_content = make_block(1, base.replace("sufficiently", "very"), 0)
    
    res_numeric = classify_pair("v1", "v2", b1, b2_numeric, False)
    assert res_numeric.diff_type == DiffType.numeric_reference
    assert res_numeric.severity == SeverityLevel.high
    
    res_layout = classify_pair("v1", "v2", b1, b2_layout, False)
    assert res_layout.diff_type == DiffType.layout_only
    assert res_layout.severity == SeverityLevel.ignore
    
    res_content = classify_pair("v1", "v2", b1, b2_content, False)
    assert res_content.diff_type == DiffType.content_change
    assert res_content.severity == SeverityLevel.medium

def test_chain_api():
    base1 = "This is a sufficiently long text to ensure similarity stays above threshold for 2024."
    base2 = "This is a sufficiently long text to ensure similarity stays above threshold for 2025."
    doc1 = DocumentModel(version_id="v1", blocks=[make_block(1, base1, 0)], extraction_warnings=[])
    doc2 = DocumentModel(version_id="v2", blocks=[make_block(1, base2, 0)], extraction_warnings=[])
    doc3 = DocumentModel(version_id="v3", blocks=[make_block(1, base2, 0), make_block(2, "New block", 1)], extraction_warnings=[])
    
    req = ChainDiffRequest(documents=[doc1, doc2, doc3])
    
    data = diff_chain(req)
    assert data.total_meaningful_diffs == 2
    assert data.high_priority_numeric_diffs == 1
