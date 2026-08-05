from typing import List, Dict, Optional, Tuple
from .schema import VersionScoreInfo

def calculate_version_score(
    version_id: str,
    total_corrections: int,
    resolved_corrections: int,
    reverted_corrections: int,
    total_meaningful_diffs: int,
    unexplained_changes: int
) -> float:
    """
    Compute a 0-100 score for a version relative to V1 (baseline).
    
    Formula:
    version_score = (corrections_retained_or_applied_correctly / total_corrections) * 60
                  + (1 - unexplained_changes_ratio) * 20
                  + (1 - reverted_corrections_ratio) * 20
                  
    Where:
    - total_corrections is the total number of items in the corrections list
    - unexplained_changes_ratio is (unexplained_changes / max(total_meaningful_diffs, 1))
    - reverted_corrections_ratio is (reverted_corrections / max(total_corrections, 1))
    """
    if total_corrections == 0:
        c_score = 60.0
        r_ratio = 0.0
    else:
        c_score = (resolved_corrections / total_corrections) * 60.0
        r_ratio = reverted_corrections / total_corrections
        
    if total_meaningful_diffs == 0:
        u_ratio = 0.0
    else:
        u_ratio = unexplained_changes / total_meaningful_diffs
        
    score = c_score + (1.0 - u_ratio) * 20.0 + (1.0 - r_ratio) * 20.0
    return max(0.0, min(100.0, score))

def evaluate_versions_and_rank(scores: List[VersionScoreInfo], baseline_id: str) -> Tuple[Optional[str], str]:
    if not scores:
        return None, "No versions evaluated."
        
    # Ignore baseline in ranking since it's the reference point
    candidates = [s for s in scores if s.version_id != baseline_id]
    if not candidates:
        return baseline_id, f"Only baseline {baseline_id} exists."
        
    # Sort descending by score
    candidates.sort(key=lambda x: x.score, reverse=True)
    
    top = candidates[0]
    
    # Check for ties or close calls (within 3 points)
    if len(candidates) > 1:
        runner_up = candidates[1]
        if top.score - runner_up.score <= 3.0:
            rationale = (
                f"{top.version_id} and {runner_up.version_id} are close "
                f"({top.score:.1f} vs {runner_up.score:.1f}) \u2014 "
                f"{top.version_id} resolved {top.resolved_corrections} corrections with "
                f"{top.reverted_corrections} reverted and {top.unexplained_changes} unexplained changes, "
                f"while {runner_up.version_id} resolved {runner_up.resolved_corrections} corrections with "
                f"{runner_up.reverted_corrections} reverted and {runner_up.unexplained_changes} unexplained changes."
            )
            return top.version_id, rationale

    rationale = (
        f"{top.version_id} scores highest ({top.score:.1f}/100): "
        f"{top.resolved_corrections} of {top.total_corrections} corrections applied and retained, "
        f"{top.reverted_corrections} reverted, {top.unexplained_changes} unexplained change(s). "
        f"Compared to baseline {baseline_id}, it is the most correct version in the chain."
    )
    return top.version_id, rationale
