from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from diff_engine.schema import BlockDiffResult
from correction_tracker.schema import CorrectionReportItem
from confidence_engine.schema import EvaluatedFinding

class Section1_VersionChainSummary(BaseModel):
    files_in_sequence: List[Dict[str, str]]
    minimum_chain_met: bool
    extraction_warnings: List[str]

class Section2_CorrectionTimeline(BaseModel):
    total_corrections: int
    summary_counts: Dict[str, int]
    timeline_items: List[CorrectionReportItem]

class Section3_MeaningfulChangeSummary(BaseModel):
    total_meaningful_diffs: int
    suppressed_layout_diffs: int
    high_priority_numeric_diffs: List[BlockDiffResult]
    content_changes: List[BlockDiffResult]
    relocated_blocks: List[BlockDiffResult]

class Section4_FinalFileRecommendation(BaseModel):
    competing_finals_analyzed: bool
    recommended_candidate: Optional[str] = None
    compliance_score: Optional[float] = None
    headline_summary: str
    reasoning_bullets: List[str]
    candidate_a: Optional[Dict[str, Any]] = None
    candidate_b: Optional[Dict[str, Any]] = None

class Section5_HumanReviewQueue(BaseModel):
    requires_human_attention: bool
    pending_items_count: int
    queue_items: List[EvaluatedFinding]

class Section6_EvidenceAndConfidence(BaseModel):
    audit_trail: List[Dict[str, Any]]

from scoring.schema import Section7_VersionMatrix
from layout_diff.schema import Section8_LayoutFormatting

class UnifiedTrustReport(BaseModel):
    report_id: str
    chain_id: str
    generated_at: str
    section_1_summary: Section1_VersionChainSummary
    section_2_corrections: Section2_CorrectionTimeline
    section_3_meaningful_changes: Section3_MeaningfulChangeSummary
    section_4_recommendation: Section4_FinalFileRecommendation
    section_5_review_queue: Section5_HumanReviewQueue
    section_6_evidence: Section6_EvidenceAndConfidence
    section_7_version_matrix: Optional[Section7_VersionMatrix] = None
    section_8_layout_formatting: Optional[Section8_LayoutFormatting] = None

from models import DocumentModel
from diff_engine.schema import ChainDiffReport
from correction_tracker.schema import CorrectionTrackingReport
from confidence_engine.schema import AuditConfidenceReport
from comparator.schema import CompetingFinalsReport

class ReportGenerationRequest(BaseModel):
    document_chain: List[DocumentModel]
    diff_report: ChainDiffReport
    correction_report: CorrectionTrackingReport
    confidence_report: AuditConfidenceReport
    comparator_report: Optional[CompetingFinalsReport] = None
    version_matrix_report: Optional[Any] = None
    layout_diff_report: Optional[Any] = None
