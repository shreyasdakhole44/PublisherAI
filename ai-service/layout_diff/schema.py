from pydantic import BaseModel
from typing import List, Optional, Any

class LayoutFinding(BaseModel):
    version: str
    page: int
    field: str
    baseline_value: Any
    this_version_value: Any
    change_type: str

class Section8_LayoutFormatting(BaseModel):
    findings: List[LayoutFinding]
