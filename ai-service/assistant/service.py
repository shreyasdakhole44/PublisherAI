import os
import json
import time
from typing import List, Dict, Any, Generator
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NVIDIA_API_BASE = "https://integrate.api.nvidia.com/v1"
MODEL_NAME = "meta/llama-3.1-70b-instruct"

# Initialize OpenAI client with NVIDIA NIM base URL
client = OpenAI(
    api_key=NVIDIA_API_KEY,
    base_url=NVIDIA_API_BASE
)

MAX_CONTEXT_TOKENS = 6000
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_MAX_REQUESTS = 20

# In-memory rate limiting dictionary keyed by owner_id+report_id
# Format: { "owner_id:report_id": [timestamp1, timestamp2, ...] }
RATE_LIMITS: Dict[str, List[float]] = {}

def check_rate_limit(owner_id: str, report_id: str):
    """Raises an exception if the rate limit is exceeded."""
    key = f"{owner_id}:{report_id}"
    now = time.time()
    
    if key not in RATE_LIMITS:
        RATE_LIMITS[key] = []
        
    # Clean up old timestamps
    RATE_LIMITS[key] = [t for t in RATE_LIMITS[key] if now - t < RATE_LIMIT_WINDOW]
    
    if len(RATE_LIMITS[key]) >= RATE_LIMIT_MAX_REQUESTS:
        raise Exception("429: Too Many Requests")
        
    RATE_LIMITS[key].append(now)

def build_context(report_data: dict) -> str:
    """
    Serializes sections in priority order. Drops full before/after evidence text first
    if the budget is hit.
    """
    context_parts = []
    
    # Priority 1: Final Recommendation
    rec = report_data.get("section_4_recommendation", {})
    context_parts.append(f"## FINAL RECOMMENDATION\nVerdict: {rec.get('headline_summary')}")
    if rec.get('recommended_candidate'):
        context_parts.append(f"Most Correct Version: {rec.get('recommended_candidate')} (Score: {rec.get('compliance_score')})")
    if rec.get('reasoning_bullets'):
        context_parts.append("Reasoning:\n- " + "\n- ".join(rec.get('reasoning_bullets', [])))
        
    # Priority 2: Version Matrix + Scores
    matrix = report_data.get("section_7_version_matrix", {})
    if matrix:
        context_parts.append(f"\n## VERSION MATRIX\nRationale: {matrix.get('rationale')}")
        for score in matrix.get('per_version_scores', []):
            context_parts.append(f"Version {score.get('version_id')}: Score {score.get('score')} | Corrections Resolved: {score.get('resolved_corrections')}/{score.get('total_corrections')} | Reverted: {score.get('reverted_corrections')}")
        
        context_parts.append("\n### Per-Correction Version Outcomes")
        for row in matrix.get('rows', []):
            context_parts.append(f"Correction '{row.get('label')}': {json.dumps(row.get('cells'))}")
            
    # Priority 3: Correction Timeline Outcomes
    timeline = report_data.get("section_2_corrections", {})
    if timeline.get("timeline_items"):
        context_parts.append("\n## CORRECTION TIMELINE OUTCOMES")
        for item in timeline.get("timeline_items", []):
            context_parts.append(f"[{item.get('id')}] {item.get('description')} -> Status: {item.get('status')} (Target: '{item.get('target_text')}')")

    # Priority 4: Review Queue
    queue = report_data.get("section_5_review_queue", {})
    if queue.get("queue_items"):
        context_parts.append("\n## HUMAN REVIEW QUEUE")
        for q in queue.get("queue_items", []):
            context_parts.append(f"Check {q.get('check_type')} -> Confidence: {q.get('confidence_score')}. {q.get('rationale')}")

    # Priority 5: Meaningful Changes
    changes = report_data.get("section_3_meaningful_changes", {})
    if changes:
        context_parts.append("\n## MEANINGFUL CHANGES SUMMARY")
        context_parts.append(f"Total Meaningful Diffs: {changes.get('total_meaningful_diffs')}")

    # Estimate tokens (~4 chars per token)
    full_context = "\n".join(context_parts)
    estimated_tokens = len(full_context) // 4
    
    truncation_flag = False
    
    # Priority 6: Evidence (only add if we have budget)
    evidence = report_data.get("section_6_evidence", {})
    if evidence.get("audit_trail") and estimated_tokens < MAX_CONTEXT_TOKENS:
        evidence_parts = ["\n## DETAILED EVIDENCE (Partial due to token budget)"]
        for trail in evidence.get("audit_trail", []):
            trail_str = f"Evidence {trail.get('finding_id')}: Location v{trail.get('version_index')}, pg {trail.get('page')}"
            
            # Check budget
            if (len(full_context) + len("\n".join(evidence_parts)) + len(trail_str)) // 4 > MAX_CONTEXT_TOKENS:
                truncation_flag = True
                break
                
            evidence_parts.append(trail_str)
            
        full_context += "\n".join(evidence_parts)
    else:
        if evidence.get("audit_trail"):
            truncation_flag = True

    if truncation_flag:
        full_context = "[FLAG: THIS BRIEF IS BASED ON A SUMMARIZED VIEW OF A LARGE REPORT]\n\n" + full_context
        
    return full_context

SYSTEM_PROMPT = """You are the Editorial Trust Assistant for a manuscript reconciliation platform. You have been given the full trust report data for ONE specific manuscript's version chain below. Answer only from this data — if something isn't in the provided report, say so explicitly rather than guessing. When asked for a summary or brief, structure your answer with: (1) a short overall verdict, (2) which version is most correct and why, citing its score, (3) a markdown comparison table of versions vs key corrections/changes, (4) specific reverted or unresolved issues to flag, (5) a recommendation. Always cite which version/page/passage supports a claim you make. Never invent a correction, version, or finding not present in the provided data. If correction-level detail is present in the data, always name the specific correction (by id and description) when discussing resolved/reverted/unexplained changes — never report only an aggregate count when detail is available."""

def generate_chat_response(report_data: dict, messages_history: List[Dict[str, str]], new_message: str = None) -> Generator[str, None, None]:
    context = build_context(report_data)
    
    messages = [
        {"role": "system", "content": f"{SYSTEM_PROMPT}\n\nREPORT CONTEXT:\n{context}"}
    ]
    
    for msg in messages_history:
        messages.append({"role": msg["role"], "content": msg["content"]})
        
    if new_message:
        messages.append({"role": "user", "content": new_message})
        
    # Call NVIDIA NIM
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        stream=True,
        max_tokens=1024,
        temperature=0.3
    )
    
    for chunk in response:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
