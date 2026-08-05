from enum import Enum
from typing import List, Optional, Literal, Any, Dict
from pydantic import BaseModel
from diff_engine.schema import ChainDiffReport
from correction_tracker.schema import CorrectionTrackingReport
from models import DocumentModel

class ConfidenceTier(str, Enum):
    high = "high"
    medium = "medium"
    low = "low"

class SignalFactors(BaseModel):
    match_type_weight: float
    similarity_margin: float
    context_stability: float
    extraction_quality: float

class ConfidenceScore(BaseModel):
    composite_score: float
    tier: ConfidenceTier
    signal_breakdown: SignalFactors
    explanation: str

class EvaluatedFinding(BaseModel):
    finding_id: str
    finding_type: Literal["diff", "correction_match"]
    source_version_id: str
    target_version_id: Optional[str] = None
    confidence: ConfidenceScore
    requires_human_review: bool
    routing_reason: Optional[str] = None
    resolved_label: Optional[str] = None
    raw_finding: Dict[str, Any]

class AuditConfidenceReport(BaseModel):
    chain_id: str
    total_findings: int
    high_confidence_count: int
    medium_confidence_count: int
    low_confidence_count: int
    human_review_queue: List[EvaluatedFinding]
    findings: List[EvaluatedFinding]

class ConfidenceEvaluateRequest(BaseModel):
    diff_report: ChainDiffReport
    correction_report: CorrectionTrackingReport
    document_chain: List[DocumentModel]
