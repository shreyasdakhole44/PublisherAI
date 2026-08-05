from typing import List
from layout_extractors.schema import LayoutModel
from .schema import LayoutFinding, Section8_LayoutFormatting

def diff_layouts(chain_layouts: List[LayoutModel]) -> Section8_LayoutFormatting:
    findings: List[LayoutFinding] = []
    
    if not chain_layouts or len(chain_layouts) < 2:
        return Section8_LayoutFormatting(findings=findings)
        
    baseline = chain_layouts[0]
    if not baseline.applicable:
        return Section8_LayoutFormatting(findings=findings)
        
    baseline_pages = {p.page_number: p for p in baseline.pages}
    
    for doc in chain_layouts[1:]:
        if not doc.applicable:
            findings.append(LayoutFinding(
                version=doc.version_id,
                page=0,
                field="format",
                baseline_value="fixed layout",
                this_version_value="reflowable layout",
                change_type="layout_not_applicable"
            ))
            continue
            
        for page in doc.pages:
            base_page = baseline_pages.get(page.page_number)
            if not base_page:
                continue
                
            if page.has_border != base_page.has_border:
                findings.append(LayoutFinding(
                    version=doc.version_id,
                    page=page.page_number,
                    field="has_border",
                    baseline_value=base_page.has_border,
                    this_version_value=page.has_border,
                    change_type="border_added" if page.has_border else "border_removed"
                ))
                
            if page.margins and base_page.margins:
                tol = 0.05
                diffs = []
                for side in ['top', 'bottom', 'left', 'right']:
                    b_val = getattr(base_page.margins, side)
                    t_val = getattr(page.margins, side)
                    if abs(b_val - t_val) > tol:
                        diffs.append(side)
                        
                if diffs:
                    findings.append(LayoutFinding(
                        version=doc.version_id,
                        page=page.page_number,
                        field="margins",
                        baseline_value=base_page.margins.dict(),
                        this_version_value=page.margins.dict(),
                        change_type=f"margin_changed_{'_'.join(diffs)}"
                    ))

    return Section8_LayoutFormatting(findings=findings)
