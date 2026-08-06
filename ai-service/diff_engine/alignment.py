import string
import difflib
from typing import List, Tuple, Dict, Optional, Set
from models import Block

def fingerprint(text: str) -> str:
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    return "".join(text.split())

def tokenize(text: str) -> Set[str]:
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    return set(text.split())

def jaccard_similarity(set1: Set[str], set2: Set[str]) -> float:
    if not set1 and not set2:
        return 1.0
    if not set1 or not set2:
        return 0.0
    return len(set1.intersection(set2)) / len(set1.union(set2))

def align_and_detect_relocations(v1_blocks: List[Block], v2_blocks: List[Block]) -> List[Tuple[Optional[Block], Optional[Block], bool]]:
    """
    Aligns blocks using LCS on exact fingerprint matches, then uses Jaccard similarity
    on remaining unaligned blocks to detect content edits and relocations.
    Returns: List of (v1_block, v2_block, is_relocated)
    """
    v1_fps = [fingerprint(b.text) for b in v1_blocks]
    v2_fps = [fingerprint(b.text) for b in v2_blocks]
    
    sm = difflib.SequenceMatcher(None, v1_fps, v2_fps)
    
    aligned_pairs = []
    unaligned_v1 = []
    unaligned_v2 = []
    
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for i, j in zip(range(i1, i2), range(j1, j2)):
                aligned_pairs.append((v1_blocks[i], v2_blocks[j], False))
        else:
            for i in range(i1, i2):
                unaligned_v1.append(v1_blocks[i])
            for j in range(j1, j2):
                unaligned_v2.append(v2_blocks[j])
                
    v1_tokens = {b.block_id: tokenize(b.text) for b in unaligned_v1}
    v2_tokens = {b.block_id: tokenize(b.text) for b in unaligned_v2}
    
    matched_v2 = set()
    final_results = list(aligned_pairs)
    
    for b1 in unaligned_v1:
        best_sim = 0.0
        best_b2 = None
        
        # Attempt exact block_id match first
        for b2 in unaligned_v2:
            if b2.block_id not in matched_v2 and b1.block_id == b2.block_id:
                best_sim = 1.0
                best_b2 = b2
                break
                
        # Fallback to Jaccard similarity
        if not best_b2:
            for b2 in unaligned_v2:
                if b2.block_id in matched_v2:
                    continue
                sim = jaccard_similarity(v1_tokens[b1.block_id], v2_tokens[b2.block_id])
                if sim > best_sim:
                    best_sim = sim
                    best_b2 = b2
                
        if best_b2 and (best_sim >= 0.75 or b1.block_id == best_b2.block_id):
            delta = abs(b1.position_hint.order_index - best_b2.position_hint.order_index)
            is_relocated = delta > 2
            final_results.append((b1, best_b2, is_relocated))
            matched_v2.add(best_b2.block_id)
        else:
            final_results.append((b1, None, False)) # Deleted
            
    for b2 in unaligned_v2:
        if b2.block_id not in matched_v2:
            final_results.append((None, b2, False)) # Added
            
    return final_results
