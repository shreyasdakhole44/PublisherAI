from pydantic import BaseModel
from typing import List, Optional

class MarginBox(BaseModel):
    top: float
    bottom: float
    left: float
    right: float
    unit: str

class PageLayout(BaseModel):
    page_number: int
    margins: Optional[MarginBox] = None
    has_border: bool = False
    border_style: Optional[str] = None
    
class LayoutModel(BaseModel):
    version_id: str
    pages: List[PageLayout]
    applicable: bool = True
