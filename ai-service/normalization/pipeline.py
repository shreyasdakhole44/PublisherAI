import re
from typing import List
from models import RawBlock, Block, PositionHint

def normalize_text(text: str) -> str:
    # 1. Strip soft hyphens (\u00AD) and zero-width spaces (\u200B)
    text = text.replace('\u00AD', '').replace('\u200B', '')
    
    # 2. Collapse hyphenation artifacts from line-wrap
    text = re.sub(r'-\s*\n\s*([a-z])', r'\1', text)
    
    # 3. Collapse whitespace runs to single spaces; unify line breaks
    text = re.sub(r'\s+', ' ', text).strip()
    
    # 4. Normalize smart quotes/dashes
    text = text.replace('‘', "'").replace('’', "'")
    text = text.replace('“', '"').replace('”', '"')
    text = text.replace('–', '-').replace('—', '-')
    
    return text

def run_normalization_pipeline(raw_blocks: List[RawBlock]) -> List[Block]:
    normalized_blocks = []
    chapter_counter = 0
    
    for idx, raw in enumerate(raw_blocks):
        norm_text = normalize_text(raw.text)
        
        if not norm_text:
            continue
            
        if raw.type == "heading":
            chapter_counter += 1
            
        block_id = f"b{idx+1:04d}"
        
        pos_hint = PositionHint(
            chapter=chapter_counter if chapter_counter > 0 else None,
            order_index=idx
        )
        
        normalized_blocks.append(Block(
            block_id=block_id,
            type=raw.type,
            text=norm_text,
            position_hint=pos_hint,
            source_span=raw.source_span,
            metadata=raw.metadata
        ))
        
    return normalized_blocks
