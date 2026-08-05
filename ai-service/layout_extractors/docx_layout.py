import docx
from io import BytesIO
from .schema import LayoutModel, PageLayout, MarginBox

def extract_docx_layout(file_bytes: bytes, version_id: str) -> LayoutModel:
    doc = docx.Document(BytesIO(file_bytes))
    
    pages = []
    
    # Check document body for any table/paragraph borders as requested
    doc_element = doc._element
    tbl_borders = doc_element.xpath('.//w:tblBorders')
    p_borders = doc_element.xpath('.//w:pBdr')
    content_has_borders = bool(tbl_borders or p_borders)
    
    # In DOCX, sections define page layouts
    for i, section in enumerate(doc.sections):
        margins = MarginBox(
            top=section.top_margin.inches if section.top_margin else 0.0,
            bottom=section.bottom_margin.inches if section.bottom_margin else 0.0,
            left=section.left_margin.inches if section.left_margin else 0.0,
            right=section.right_margin.inches if section.right_margin else 0.0,
            unit="inch"
        )
        
        has_border = content_has_borders
        
        # Find borders inside the sectPr for page borders
        sect_pr = section._sectPr
        pg_borders = sect_pr.xpath('.//w:pgBorders')
        if pg_borders:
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
