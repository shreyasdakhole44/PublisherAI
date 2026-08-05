import fitz
from typing import List, Tuple
from models import RawBlock, SourceSpan
from .base import BaseExtractor

class PdfExtractor(BaseExtractor):
    def extract(self, file_bytes: bytes, filename: str) -> Tuple[List[RawBlock], List[str]]:
        warnings = []
        blocks = []
        
        try:
            doc = fitz.open("pdf", file_bytes)
        except Exception as e:
            warnings.append(f"Failed to parse PDF: {e}")
            return blocks, warnings
            
        all_page_blocks = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # get_text("blocks") returns tuples: (x0, y0, x1, y1, text, block_no, block_type)
            page_dict_blocks = page.get_text("blocks")
            text_blocks = [b for b in page_dict_blocks if b[6] == 0] # block_type == 0 is text
            
            # Detect scanned page
            full_text = page.get_text("text").strip()
            if not full_text or len(full_text) < 50: # arbitrary threshold for near-empty
                images = page.get_images()
                if images and len(text_blocks) < 3:
                    warnings.append(f"Page {page_num + 1}: possible scanned page — no OCR applied")
                    
            all_page_blocks.append(text_blocks)
            
        # Strip headers and footers
        # Identify recurring texts at similar Y coordinates
        header_footer_candidates = {}
        for page_num, text_blocks in enumerate(all_page_blocks):
            for b in text_blocks:
                y_center = (b[1] + b[3]) / 2
                text = b[4].strip()
                if not text: continue
                # We can bucket by approximate Y
                y_bucket = round(y_center / 20) * 20
                key = (y_bucket, text)
                header_footer_candidates[key] = header_footer_candidates.get(key, 0) + 1
                
        # If a candidate appears on multiple pages, mark it to be stripped
        num_pages = len(doc)
        to_strip = {key for key, count in header_footer_candidates.items() if count > 1 and count >= num_pages * 0.3}
        
        para_index = 0
        
        for page_num, text_blocks in enumerate(all_page_blocks):
            # Sort into columns
            # We cluster by x0
            columns = {}
            for b in text_blocks:
                x0 = b[0]
                y_center = (b[1] + b[3]) / 2
                text = b[4].strip()
                if not text: continue
                
                # Strip headers/footers
                y_bucket = round(y_center / 20) * 20
                if (y_bucket, text) in to_strip:
                    continue
                    
                # Strip standalone page numbers
                if text.isdigit() and len(text) < 5:
                    # check if it's near top/bottom margin
                    page = doc[page_num]
                    if y_center < 50 or y_center > page.rect.height - 50:
                        continue
                        
                col_bucket = round(x0 / 50) * 50
                if col_bucket not in columns:
                    columns[col_bucket] = []
                columns[col_bucket].append(b)
                
            sorted_cols = sorted(columns.keys())
            for col in sorted_cols:
                # Sort top-to-bottom within column
                col_blocks = sorted(columns[col], key=lambda x: x[1])
                for b in col_blocks:
                    text = b[4].strip()
                    blocks.append(RawBlock(
                        type="paragraph",
                        text=text,
                        source_span=SourceSpan(file=filename, para_index=para_index)
                    ))
                    para_index += 1
        
        if not blocks:
            warnings.append({"warning": "scanned_pdf", "message": "Scanned PDF detected with near-zero extractable text. Please OCR first."})
                    
        return blocks, warnings
