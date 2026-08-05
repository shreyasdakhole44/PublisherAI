import enum
from typing import List, Dict, Optional
from pydantic import BaseModel
from models import DocumentModel

class DiffType(str, enum.Enum):
    unmodified = "unmodified"
    layout_only = "layout_only"
    numeric_reference = "numeric_reference"
    content_change = "content_change"
    relocated = "relocated"
    added = "added"
    deleted = "deleted"

class SeverityLevel(str, enum.Enum):
    ignore = "ignore"
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class TextSpan(BaseModel):
    file_name: str
    version_id: str
    block_id: str
    start_char: int
    end_char: int
    text_snippet: str

class AuditEvidence(BaseModel):
    source_file: Optional[str]
    target_file: Optional[str]
    source_block_id: Optional[str]
    target_block_id: Optional[str]
    before_span: Optional[TextSpan]
    after_span: Optional[TextSpan]
    diff_type: DiffType
    severity: SeverityLevel
    explanation: str

class BlockDiffResult(BaseModel):
    diff_id: str
    diff_type: DiffType
    severity: SeverityLevel
    source_version_id: Optional[str]
    target_version_id: Optional[str]
    source_block_id: Optional[str]
    target_block_id: Optional[str]
    before_text: Optional[str]
    after_text: Optional[str]
    relocation_distance: Optional[int] = None
    evidence: AuditEvidence

class ChainDiffReport(BaseModel):
    chain_id: str
    version_pair_diffs: Dict[str, List[BlockDiffResult]]
    total_meaningful_diffs: int
    suppressed_layout_diffs: int
    high_priority_numeric_diffs: int

class ChainDiffRequest(BaseModel):
    documents: List[DocumentModel]
