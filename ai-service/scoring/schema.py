from pydantic import BaseModel
from typing import Dict, List, Optional

class VersionScoreInfo(BaseModel):
    version_id: str
    score: float
    total_corrections: int
    resolved_corrections: int
    reverted_corrections: int
    unexplained_changes: int

class VersionMatrixRow(BaseModel):
    row_id: str
    label: str
    row_type: str # "correction" or "change"
    cells: Dict[str, str]
    confidence_per_cell: Dict[str, float]

class Section7_VersionMatrix(BaseModel):
    versions: List[str]
    rows: List[VersionMatrixRow]
    per_version_scores: List[VersionScoreInfo]
    most_correct_version: Optional[str] = None
    rationale: str
