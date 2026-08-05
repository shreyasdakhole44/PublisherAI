from tests.test_diff_engine import make_block
from models import DocumentModel, PositionHint, SourceSpan
from diff_engine.schema import ChainDiffRequest
from main import diff_chain
import traceback

try:
    doc1 = DocumentModel(version_id="v1", blocks=[make_block(1, "Hello 2024", 0)], extraction_warnings=[])
    doc2 = DocumentModel(version_id="v2", blocks=[make_block(1, "Hello 2025", 0)], extraction_warnings=[])
    doc3 = DocumentModel(version_id="v3", blocks=[make_block(1, "Hello 2025", 0), make_block(2, "New block", 1)], extraction_warnings=[])
    
    req = ChainDiffRequest(documents=[doc1, doc2, doc3])
    
    data = diff_chain(req)
    print("TOTAL:", data.total_meaningful_diffs)
    print("NUMERIC:", data.high_priority_numeric_diffs)
    for k, v in data.version_pair_diffs.items():
        print(f"--- {k} ---")
        for res in v:
            print(res.diff_type, res.old_text, "->", res.new_text)
except Exception as e:
    traceback.print_exc()
