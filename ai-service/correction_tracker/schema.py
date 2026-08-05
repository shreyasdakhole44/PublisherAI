from enum import Enum
from typing import List, Optional
from pydantic import BaseModel
from models import DocumentModel

class CorrectionStatus(str, Enum):
    not_found = "not_found"
    applied = "applied"
    retained = "retained"
    reverted = "reverted"
    uncertain = "uncertain"

class MatchType(str, Enum):
    exact = "exact"
    fuzzy = "fuzzy"
    semantic = "semantic"
    none = "none"

class CorrectionInput(BaseModel):
    id: str
    description: str
    target_text: str
    context_hint: Optional[str] = None

class VersionMatch(BaseModel):
    version_id: str
    matched_block_id: Optional[str] = None
    match_type: MatchType
    confidence_score: float
    matched_text_snippet: Optional[str] = None

class CorrectionReportItem(BaseModel):
    correction_id: str
    description: str
    target_text: str
    first_appeared_version: Optional[str] = None
    final_outcome: CorrectionStatus
    version_history: List[VersionMatch]
    requires_human_review: bool
    review_reason: Optional[str] = None

class CorrectionTrackingReport(BaseModel):
    chain_id: str
    total_corrections: int
    applied_count: int
    retained_count: int
    reverted_count: int
    not_found_count: int
    uncertain_count: int
    items: List[CorrectionReportItem]

class TrackRequest(BaseModel):
    corrections: List[CorrectionInput]
    normalized_chain: List[DocumentModel]
