from .schema import ConfidenceScore, ConfidenceTier, SignalFactors

def compute_confidence(
    match_type_weight: float,
    similarity_margin: float,
    context_stability: float,
    extraction_quality: float
) -> ConfidenceScore:
    
    score = (
        (match_type_weight * 0.35) +
        (similarity_margin * 0.25) +
        (context_stability * 0.20) +
        (extraction_quality * 0.20)
    )
    
    # Bound score to [0, 1.0]
    score = max(0.0, min(1.0, score))
    
    tier = ConfidenceTier.low
    explanation_parts = []
    
    if score >= 0.85:
        tier = ConfidenceTier.high
        explanation_parts.append(f"High confidence ({score:.2f}).")
    elif score >= 0.65:
        tier = ConfidenceTier.medium
        explanation_parts.append(f"Medium confidence ({score:.2f}).")
    else:
        tier = ConfidenceTier.low
        explanation_parts.append(f"Low confidence ({score:.2f}).")
        
    if extraction_quality < 1.0:
        explanation_parts.append("Degraded extraction quality detected.")
    if match_type_weight < 0.75:
        explanation_parts.append("Weak semantic match type.")
    if context_stability < 1.0:
        explanation_parts.append("Surrounding context is unstable or altered.")
        
    return ConfidenceScore(
        composite_score=score,
        tier=tier,
        signal_breakdown=SignalFactors(
            match_type_weight=match_type_weight,
            similarity_margin=similarity_margin,
            context_stability=context_stability,
            extraction_quality=extraction_quality
        ),
        explanation=" ".join(explanation_parts)
    )
