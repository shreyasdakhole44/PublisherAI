from pydantic import BaseModel
from typing import List, Optional, Literal

class SourceSpan(BaseModel):
    file: str
    para_index: int

class PositionHint(BaseModel):
    chapter: Optional[int]
    order_index: int

class Block(BaseModel):
    block_id: str
    type: Literal["paragraph", "heading", "table_cell", "caption", "footnote"]
    text: str
    position_hint: PositionHint
    source_span: SourceSpan
    metadata: Optional[dict] = None

class DocumentModel(BaseModel):
    version_id: str
    blocks: List[Block]
    extraction_warnings: List[str]

class RawBlock(BaseModel):
    """Raw block extracted before normalization. Doesn't have ID or position hint yet."""
    type: str
    text: str
    source_span: SourceSpan
    metadata: Optional[dict] = None
