import json
from ..schema import UnifiedTrustReport

def generate_json(report: UnifiedTrustReport) -> str:
    return report.model_dump_json(indent=2)
