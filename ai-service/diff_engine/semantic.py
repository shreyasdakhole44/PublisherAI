import re
import difflib
import uuid
from typing import Optional, List, Tuple
from models import Block
from .schema import BlockDiffResult, DiffType, SeverityLevel
from .evidence import build_text_span, build_evidence

LAYOUT_CHARS = set(" \t\n\r\x0b\x0c" + '""\'\'-–—\u00AD\u200B.,;') 
NUMERIC_REGEX = re.compile(r'\d+|Figure \d+|Table \d+|Section \d+|Chapter \d+|Page \d+|\[\d+\]', re.IGNORECASE)

def is_layout_only(text1: str, text2: str) -> bool:
    t1 = "".join(c for c in text1 if c not in LAYOUT_CHARS)
    t2 = "".join(c for c in text2 if c not in LAYOUT_CHARS)
    return t1 == t2

def contains_numeric_reference(text: str) -> bool:
    return bool(NUMERIC_REGEX.search(text))

def classify_pair(v1_id: str, v2_id: str, b1: Optional[Block], b2: Optional[Block], is_relocated: bool) -> BlockDiffResult:
    diff_id = str(uuid.uuid4())
    
    if not b1 and b2:
        return BlockDiffResult(
            diff_id=diff_id,
            diff_type=DiffType.added,
            severity=SeverityLevel.medium,
            source_version_id=v1_id,
            target_version_id=v2_id,
            source_block_id=None,
            target_block_id=b2.block_id,
            before_text=None,
            after_text=b2.text,
            evidence=build_evidence(
                target_block=b2,
                diff_type=DiffType.added,
                severity=SeverityLevel.medium,
                explanation=f"Block added in {v2_id}."
            )
        )
        
    if b1 and not b2:
        return BlockDiffResult(
            diff_id=diff_id,
            diff_type=DiffType.deleted,
            severity=SeverityLevel.medium,
            source_version_id=v1_id,
            target_version_id=v2_id,
            source_block_id=b1.block_id,
            target_block_id=None,
            before_text=b1.text,
            after_text=None,
            evidence=build_evidence(
                source_block=b1,
                diff_type=DiffType.deleted,
                severity=SeverityLevel.medium,
                explanation=f"Block deleted in {v2_id}."
            )
        )
        
    if b1.text == b2.text and not is_relocated:
        return BlockDiffResult(
            diff_id=diff_id,
            diff_type=DiffType.unmodified,
            severity=SeverityLevel.ignore,
            source_version_id=v1_id,
            target_version_id=v2_id,
            source_block_id=b1.block_id,
            target_block_id=b2.block_id,
            before_text=b1.text,
            after_text=b2.text,
            evidence=build_evidence(
                source_block=b1,
                target_block=b2,
                diff_type=DiffType.unmodified,
                severity=SeverityLevel.ignore,
                explanation="No changes detected."
            )
        )
        
    if is_relocated and b1.text == b2.text:
        dist = abs(b1.position_hint.order_index - b2.position_hint.order_index)
        return BlockDiffResult(
            diff_id=diff_id,
            diff_type=DiffType.relocated,
            severity=SeverityLevel.low,
            source_version_id=v1_id,
            target_version_id=v2_id,
            source_block_id=b1.block_id,
            target_block_id=b2.block_id,
            before_text=b1.text,
            after_text=b2.text,
            relocation_distance=dist,
            evidence=build_evidence(
                source_block=b1,
                target_block=b2,
                diff_type=DiffType.relocated,
                severity=SeverityLevel.low,
                explanation=f"Block relocated from index {b1.position_hint.order_index} to index {b2.position_hint.order_index}."
            )
        )
        
    sm = difflib.SequenceMatcher(None, b1.text, b2.text)
    
    diff_type = DiffType.content_change
    severity = SeverityLevel.medium
    
    changed_v1 = []
    changed_v2 = []
    
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ('replace', 'delete', 'insert'):
            changed_v1.append(b1.text[i1:i2])
            changed_v2.append(b2.text[j1:j2])
            
    v1_diff_text = "".join(changed_v1)
    v2_diff_text = "".join(changed_v2)
    
    explanation = "Content modified."
    
    if is_layout_only(v1_diff_text, v2_diff_text):
        diff_type = DiffType.layout_only
        severity = SeverityLevel.ignore
        explanation = "Layout, whitespace, or punctuation changes only."
    elif contains_numeric_reference(v1_diff_text) or contains_numeric_reference(v2_diff_text):
        diff_type = DiffType.numeric_reference
        severity = SeverityLevel.high
        explanation = f"Critical numeric or reference modification detected."
    elif is_relocated:
        diff_type = DiffType.relocated
        explanation = "Block relocated and modified."
        
    dist = abs(b1.position_hint.order_index - b2.position_hint.order_index) if is_relocated else None
    
    first_op = next((op for op in sm.get_opcodes() if op[0] != 'equal'), None)
    before_span = None
    after_span = None
    
    if first_op:
        tag, i1, i2, j1, j2 = first_op
        snippet_b1 = b1.text[max(0, i1-10):min(len(b1.text), i2+10)]
        snippet_b2 = b2.text[max(0, j1-10):min(len(b2.text), j2+10)]
        
        before_span = build_text_span(b1, v1_id, i1, i2, snippet_b1)
        after_span = build_text_span(b2, v2_id, j1, j2, snippet_b2)
        
    return BlockDiffResult(
        diff_id=diff_id,
        diff_type=diff_type,
        severity=severity,
        source_version_id=v1_id,
        target_version_id=v2_id,
        source_block_id=b1.block_id,
        target_block_id=b2.block_id,
        before_text=b1.text,
        after_text=b2.text,
        relocation_distance=dist,
        evidence=build_evidence(
            source_block=b1,
            target_block=b2,
            before_span=before_span,
            after_span=after_span,
            diff_type=diff_type,
            severity=severity,
            explanation=explanation
        )
    )
