import csv
import json
import io
from typing import List
from .schema import CorrectionInput

def parse_csv_corrections(content: str) -> List[CorrectionInput]:
    corrections = []
    reader = csv.DictReader(io.StringIO(content))
    for row in reader:
        c_id = row.get("id") or row.get("correction_id")
        desc = row.get("description") or row.get("desc", "")
        target = row.get("target_text") or row.get("target", "")
        hint = row.get("context_hint") or row.get("context")
        
        if c_id and target:
            corrections.append(CorrectionInput(
                id=str(c_id),
                description=str(desc),
                target_text=str(target),
                context_hint=str(hint) if hint else None
            ))
    return corrections

def parse_json_corrections(content: str) -> List[CorrectionInput]:
    data = json.loads(content)
    if isinstance(data, dict) and "corrections" in data:
        data = data["corrections"]
        
    corrections = []
    for item in data:
        c_id = item.get("id") or item.get("correction_id")
        target = item.get("target_text") or item.get("target", "")
        if c_id and target:
            corrections.append(CorrectionInput(
                id=str(c_id),
                description=str(item.get("description", "")),
                target_text=str(target),
                context_hint=item.get("context_hint")
            ))
            
    return corrections
