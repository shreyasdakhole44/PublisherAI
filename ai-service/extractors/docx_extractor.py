import io
from bs4 import BeautifulSoup
from lxml import etree
from typing import List, Tuple, Dict
import docx
from docx.document import Document
from models import RawBlock, SourceSpan
from .base import BaseExtractor

class DocxExtractor(BaseExtractor):
    def extract(self, file_bytes: bytes, filename: str) -> Tuple[List[RawBlock], List[str]]:
        warnings = []
        blocks = []
        
        # Load docx
        if not file_bytes.startswith(b'PK\x03\x04'):
            warnings.append("File is not a valid DOCX — possibly a legacy .doc file or corrupted upload")
            return blocks, warnings
            
        doc_stream = io.BytesIO(file_bytes)
        try:
            doc = docx.Document(doc_stream)
        except Exception as e:
            warnings.append(f"Failed to parse DOCX: {e}")
            return blocks, warnings

        # Extract comments
        comments_dict = self._extract_comments(doc)

        para_index = 0
        
        # Helper to process a paragraph
        def process_paragraph(p, force_type=None, metadata=None):
            nonlocal para_index
            text, tc_warnings = self._resolve_tracked_changes(p)
            for w in tc_warnings:
                if w not in warnings:
                    warnings.append(w)
                    
            text = text.strip()
            if not text:
                return
                
            block_type = force_type
            if not block_type:
                style_name = p.style.name if p.style else ""
                if "Heading" in style_name:
                    block_type = "heading"
                elif "Caption" in style_name:
                    block_type = "caption"
                else:
                    block_type = "paragraph"
            
            # Match comments anchored in this paragraph
            block_metadata = metadata or {}
            p_xml = p._p.xml
            # Naive comment mapping: check if commentReference ID is in paragraph XML
            for c_id, c_text in comments_dict.items():
                if f'w:commentReference w:id="{c_id}"' in p_xml:
                    if 'comments' not in block_metadata:
                        block_metadata['comments'] = []
                    block_metadata['comments'].append(c_text)

            blocks.append(RawBlock(
                type=block_type,
                text=text,
                source_span=SourceSpan(file=filename, para_index=para_index),
                metadata=block_metadata if block_metadata else None
            ))
            para_index += 1

        # We need to iterate over document blocks in order (paragraphs and tables)
        for element in doc.element.body:
            if element.tag.endswith('p'):
                from docx.text.paragraph import Paragraph
                process_paragraph(Paragraph(element, doc))
            elif element.tag.endswith('tbl'):
                from docx.table import Table
                table = Table(element, doc)
                for r_idx, row in enumerate(table.rows):
                    for c_idx, cell in enumerate(row.cells):
                        for p in cell.paragraphs:
                            process_paragraph(p, force_type="table_cell", metadata={"row": r_idx, "col": c_idx})
        
        # Extract footnotes and endnotes
        notes = self._extract_notes(doc)
        for note_text in notes:
            blocks.append(RawBlock(
                type="footnote",
                text=note_text.strip(),
                source_span=SourceSpan(file=filename, para_index=para_index)
            ))
            para_index += 1
            
        return blocks, warnings

    def _resolve_tracked_changes(self, paragraph) -> Tuple[str, List[str]]:
        """
        Returns (resolved_text, warnings)
        w:ins = keep text
        w:del = ignore text
        """
        xml = paragraph._p.xml
        soup = BeautifulSoup(xml, 'xml')
        
        warnings = []
        
        # Check for w:ins
        inserts = soup.find_all('ins')
        for ins in inserts:
            author = ins.get('w:author', 'Unknown')
            date = ins.get('w:date', 'Unknown')
            text_nodes = ins.find_all('t')
            ins_text = "".join(t.text for t in text_nodes)
            if ins_text:
                warnings.append(f"Tracked change (Insert) by {author} on {date}: '{ins_text}'")

        # Check for w:del
        deletes = soup.find_all('del')
        for d in deletes:
            author = d.get('w:author', 'Unknown')
            date = d.get('w:date', 'Unknown')
            # Deletions are stored in w:delText
            del_texts = d.find_all('delText')
            del_text_str = "".join(t.text for t in del_texts)
            if del_text_str:
                warnings.append(f"Tracked change (Delete) by {author} on {date}: '{del_text_str}'")
                
        # Resolve final text by just taking regular text and inserted text.
        # python-docx `paragraph.text` already largely returns the current visible text,
        # but let's be careful. Actually `paragraph.text` includes w:ins but excludes w:delText.
        # So paragraph.text is already the final accepted state!
        
        return paragraph.text, warnings

    def _extract_comments(self, doc) -> Dict[str, str]:
        comments = {}
        try:
            part = doc.part
            for rel in part.rels.values():
                if "comments" in rel.reltype:
                    comments_part = rel.target_part
                    xml = comments_part.blob
                    soup = BeautifulSoup(xml, 'xml')
                    for comment in soup.find_all('comment'):
                        c_id = comment.get('w:id')
                        c_text = "".join(t.text for t in comment.find_all('t'))
                        comments[c_id] = c_text
        except Exception:
            pass
        return comments
        
    def _extract_notes(self, doc) -> List[str]:
        notes = []
        try:
            part = doc.part
            for rel in part.rels.values():
                if "footnotes" in rel.reltype or "endnotes" in rel.reltype:
                    notes_part = rel.target_part
                    xml = notes_part.blob
                    soup = BeautifulSoup(xml, 'xml')
                    for note in soup.find_all(['footnote', 'endnote']):
                        n_id = note.get('w:id')
                        if n_id in ['-1', '0']: # Standard separator ids
                            continue
                        text = "".join(t.text for t in note.find_all('t'))
                        notes.append(text)
        except Exception:
            pass
        return notes
