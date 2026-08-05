import fitz
from .schema import LayoutModel, PageLayout, MarginBox

def extract_pdf_layout(file_bytes: bytes, version_id: str) -> LayoutModel:
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    
    pages = []
    
    for i, page in enumerate(doc):
        rect = page.rect
        
        # Estimate margins using page bound vs text bound
        text_dict = page.get_text("dict")
        bbox = None
        
        if "blocks" in text_dict and text_dict["blocks"]:
            blocks = text_dict["blocks"]
            x0 = min([b.get("bbox", [0,0,0,0])[0] for b in blocks if "bbox" in b])
            y0 = min([b.get("bbox", [0,0,0,0])[1] for b in blocks if "bbox" in b])
            x1 = max([b.get("bbox", [0,0,0,0])[2] for b in blocks if "bbox" in b])
            y1 = max([b.get("bbox", [0,0,0,0])[3] for b in blocks if "bbox" in b])
            bbox = (x0, y0, x1, y1)
        else:
            bbox = (0, 0, rect.width, rect.height)
            
        margins = MarginBox(
            top=max(0, bbox[1] / 72.0),
            bottom=max(0, (rect.height - bbox[3]) / 72.0),
            left=max(0, bbox[0] / 72.0),
            right=max(0, (rect.width - bbox[2]) / 72.0),
            unit="inch"
        )
        
        # Check for borders
        has_border = False
        drawings = page.get_drawings()
        if len(drawings) > 0:
            has_border = True
            
        pages.append(PageLayout(
            page_number=i + 1,
            margins=margins,
            has_border=has_border
        ))
        
    return LayoutModel(
        version_id=version_id,
        pages=pages,
        applicable=True
    )
