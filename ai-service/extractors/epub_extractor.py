import zipfile
import io
from bs4 import BeautifulSoup
from typing import List, Tuple
from models import RawBlock, SourceSpan
from .base import BaseExtractor

class EpubExtractor(BaseExtractor):
    def extract(self, file_bytes: bytes, filename: str) -> Tuple[List[RawBlock], List[str]]:
        warnings = []
        blocks = []
        
        try:
            zf = zipfile.ZipFile(io.BytesIO(file_bytes))
        except zipfile.BadZipFile:
            warnings.append("Failed to open EPUB: invalid zip file.")
            return blocks, warnings

        # 1. Find container.xml to get OPF
        opf_path = None
        try:
            container_xml = zf.read("META-INF/container.xml")
            soup = BeautifulSoup(container_xml, "xml")
            rootfile = soup.find("rootfile")
            if rootfile:
                opf_path = rootfile.get("full-path")
        except Exception:
            pass
            
        if not opf_path:
            warnings.append("Failed to find OPF path in EPUB.")
            return blocks, warnings
            
        # 2. Read OPF to get spine (reading order)
        try:
            opf_content = zf.read(opf_path)
            soup = BeautifulSoup(opf_content, "xml")
            manifest = {item.get("id"): item.get("href") for item in soup.find_all("item")}
            spine = [item.get("idref") for item in soup.find("spine").find_all("itemref")]
            
            # resolve relative paths
            opf_dir = opf_path.rsplit("/", 1)[0] + "/" if "/" in opf_path else ""
            reading_order_paths = []
            for idref in spine:
                if idref in manifest:
                    href = manifest[idref]
                    reading_order_paths.append(opf_dir + href)
        except Exception as e:
            warnings.append(f"Failed to parse OPF: {e}")
            return blocks, warnings

        # 3. Extract XHTML files
        para_index = 0
        for path in reading_order_paths:
            try:
                content = zf.read(path)
                doc_soup = BeautifulSoup(content, 'html.parser')
                
                # Remove all style attributes and class attributes, style tags
                for style_tag in doc_soup.find_all('style'):
                    style_tag.decompose()
                for tag in doc_soup.find_all(True):
                    tag.attrs = {k: v for k, v in tag.attrs.items() if k not in ['style', 'class']}
                    
                # Walk blocks in document order
                block_tags = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'td', 'th', 'figcaption', 'div']
                for tag in doc_soup.find_all(block_tags):
                    # Prevent double counting if nested
                    has_block_child = any(child.name in block_tags for child in tag.find_all(recursive=False))
                    if has_block_child and tag.name == 'div':
                        continue
                        
                    text = tag.get_text(separator=' ', strip=True)
                    if not text:
                        continue
                        
                    block_type = "paragraph"
                    if tag.name.startswith('h') and len(tag.name) == 2:
                        block_type = "heading"
                    elif tag.name in ['td', 'th']:
                        block_type = "table_cell"
                    elif tag.name == 'figcaption':
                        block_type = "caption"
                        
                    role = tag.get('role', '')
                    if 'doc-footnote' in role or 'footnote' in tag.get('id', '').lower():
                        block_type = "footnote"
                        
                    blocks.append(RawBlock(
                        type=block_type,
                        text=text,
                        source_span=SourceSpan(file=filename, para_index=para_index)
                    ))
                    para_index += 1
            except Exception as e:
                warnings.append(f"Failed to read {path}: {e}")
                
        return blocks, warnings
