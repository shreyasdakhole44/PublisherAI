from typing import List, Optional
from pydantic import BaseModel
from models import DocumentModel
from correction_tracker.schema import CorrectionTrackingReport
from diff_engine.schema import ChainDiffReport

class UnexplainedChange(BaseModel):
    change_id: str
    block_id_candidate_a: Optional[str] = None
    block_id_candidate_b: Optional[str] = None
    diff_type: str
    description: str
    severity: str

class CandidateAssessment(BaseModel):
    candidate_id: str
    filename: str
    missing_corrections: List[str]
    reverted_corrections: List[str]
    unexplained_changes: List[UnexplainedChange]
    score: float

class ComparatorRecommendation(BaseModel):
    preferred_candidate: str
    confidence_score: float
    headline_summary: str
    detailed_reasoning: List[str]

class CompetingFinalsReport(BaseModel):
    chain_id: str
    candidate_a_assessment: CandidateAssessment
    candidate_b_assessment: CandidateAssessment
    direct_diff_count: int
    recommendation: ComparatorRecommendation

class CompareRequest(BaseModel):
    candidate_a: DocumentModel
    candidate_b: DocumentModel
    baseline_document: DocumentModel
    corrections_report: CorrectionTrackingReport
    chain_diff_report: Optional[ChainDiffReport] = None
