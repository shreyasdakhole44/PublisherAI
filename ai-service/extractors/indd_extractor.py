import zipfile
import io
from bs4 import BeautifulSoup
from typing import List, Tuple
from models import RawBlock, SourceSpan
from .base import BaseExtractor

class InddExtractor(BaseExtractor):
    def extract(self, file_bytes: bytes, filename: str) -> Tuple[List[RawBlock], List[str]]:
        warnings = []
        blocks = []
        
        is_zip = False
        try:
            with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
                is_zip = True
        except Exception:
            pass
            
        if not is_zip:
            if filename.lower().endswith('.indd'):
                warnings.append("Raw .indd binary detected. IDML export is required.")
            else:
                warnings.append("Failed to open file. IDML format required.")
            return blocks, warnings
            
        try:
            zf = zipfile.ZipFile(io.BytesIO(file_bytes))
        except zipfile.BadZipFile:
            warnings.append("Failed to open IDML: invalid zip file.")
            return blocks, warnings
            
        para_index = 0
        
        story_files = [n for n in zf.namelist() if n.startswith("Stories/") and n.endswith(".xml")]
        
        for story_file in story_files:
            try:
                xml_content = zf.read(story_file)
                soup = BeautifulSoup(xml_content, 'xml')
                
                for p_range in soup.find_all('ParagraphStyleRange'):
                    style_str = p_range.get('AppliedParagraphStyle', '')
                    
                    contents = p_range.find_all('Content')
                    text = "".join(c.text for c in contents).strip()
                    if not text:
                        continue
                        
                    block_type = "paragraph"
                    style_lower = style_str.lower()
                    if "heading" in style_lower:
                        block_type = "heading"
                    elif "caption" in style_lower:
                        block_type = "caption"
                    elif "footnote" in style_lower:
                        block_type = "footnote"
                        
                    blocks.append(RawBlock(
                        type=block_type,
                        text=text,
                        source_span=SourceSpan(file=filename, para_index=para_index)
                    ))
                    para_index += 1
            except Exception as e:
                warnings.append(f"Failed to read {story_file}: {e}")
                
        return blocks, warnings
