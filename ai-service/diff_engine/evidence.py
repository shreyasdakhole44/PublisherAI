from typing import Optional
from models import Block
from .schema import TextSpan, AuditEvidence, DiffType, SeverityLevel

def build_text_span(block: Block, version_id: str, start_char: int, end_char: int, text_snippet: str) -> TextSpan:
    return TextSpan(
        file_name=block.source_span.file,
        version_id=version_id,
        block_id=block.block_id,
        start_char=start_char,
        end_char=end_char,
        text_snippet=text_snippet
    )

def build_evidence(
    source_block: Optional[Block] = None,
    target_block: Optional[Block] = None,
    before_span: Optional[TextSpan] = None,
    after_span: Optional[TextSpan] = None,
    diff_type: DiffType = DiffType.unmodified,
    severity: SeverityLevel = SeverityLevel.ignore,
    explanation: str = ""
) -> AuditEvidence:
    return AuditEvidence(
        source_file=source_block.source_span.file if source_block else None,
        target_file=target_block.source_span.file if target_block else None,
        source_block_id=source_block.block_id if source_block else None,
        target_block_id=target_block.block_id if target_block else None,
        before_span=before_span,
        after_span=after_span,
        diff_type=diff_type,
        severity=severity,
        explanation=explanation
    )
