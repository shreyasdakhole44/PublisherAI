import string
import difflib
from typing import List, Optional, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from models import DocumentModel, Block
from .schema import MatchType, VersionMatch, CorrectionInput

def tokenize_clean(text: str) -> set:
    text = text.lower().translate(str.maketrans('', '', string.punctuation))
    return set(text.split())

def evaluate_match(correction: CorrectionInput, doc: DocumentModel) -> VersionMatch:
    target = correction.target_text.strip()
    target_lower = target.lower()
    hint = correction.context_hint.lower() if correction.context_hint else ""
    
    best_exact = None
    best_fuzzy = None
    best_fuzzy_score = 0.0
    
    target_tokens = tokenize_clean(target)
    
    for block in doc.blocks:
        block_text = block.text
        block_lower = block_text.lower()
        
        # 1. Exact Match
        if target_lower in block_lower:
            if hint and (hint in block_lower or (block.position_hint.chapter and str(block.position_hint.chapter) in hint)):
                return VersionMatch(
                    version_id=doc.version_id,
                    matched_block_id=block.block_id,
                    match_type=MatchType.exact,
                    confidence_score=1.0,
                    matched_text_snippet=block_text
                )
            if not best_exact:
                best_exact = block
                
        # 2. Fuzzy Match
        block_tokens = tokenize_clean(block_text)
        if target_tokens and block_tokens:
            intersection = target_tokens.intersection(block_tokens)
            target_coverage = len(intersection) / len(target_tokens)
            
            if target_coverage > best_fuzzy_score:
                best_fuzzy_score = target_coverage
                best_fuzzy = block

    if best_exact:
        return VersionMatch(
            version_id=doc.version_id,
            matched_block_id=best_exact.block_id,
            match_type=MatchType.exact,
            confidence_score=1.0,
            matched_text_snippet=best_exact.text
        )
        
    if best_fuzzy and best_fuzzy_score >= 0.70:
        return VersionMatch(
            version_id=doc.version_id,
            matched_block_id=best_fuzzy.block_id,
            match_type=MatchType.fuzzy,
            confidence_score=0.70 + (best_fuzzy_score * 0.25),
            matched_text_snippet=best_fuzzy.text
        )
        
    # 3. Semantic Match
    if doc.blocks and target.strip():
        corpus = [b.text for b in doc.blocks]
        corpus.append(target)
        
        try:
            vectorizer = TfidfVectorizer(stop_words='english')
            tfidf = vectorizer.fit_transform(corpus)
            target_vec = tfidf[-1]
            doc_vecs = tfidf[:-1]
            
            cosine_sims = cosine_similarity(target_vec, doc_vecs).flatten()
            best_idx = int(cosine_sims.argmax())
            best_sim = float(cosine_sims[best_idx])
            
            if best_sim >= 0.65:
                return VersionMatch(
                    version_id=doc.version_id,
                    matched_block_id=doc.blocks[best_idx].block_id,
                    match_type=MatchType.semantic,
                    confidence_score=best_sim,
                    matched_text_snippet=doc.blocks[best_idx].text
                )
            else:
                return VersionMatch(
                    version_id=doc.version_id,
                    matched_block_id=None,
                    match_type=MatchType.none,
                    confidence_score=best_sim,
                    matched_text_snippet=None
                )
        except Exception:
            pass 
            
    return VersionMatch(
        version_id=doc.version_id,
        matched_block_id=None,
        match_type=MatchType.none,
        confidence_score=0.0,
        matched_text_snippet=None
    )
