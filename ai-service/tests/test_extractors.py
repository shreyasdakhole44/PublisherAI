import os
import pytest
from extractors.docx_extractor import DocxExtractor
from extractors.pdf_extractor import PdfExtractor
from extractors.epub_extractor import EpubExtractor
from extractors.indd_extractor import InddExtractor
from normalization.pipeline import run_normalization_pipeline

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")

def test_docx_extractor():
    with open(os.path.join(FIXTURES_DIR, "sample.docx"), "rb") as f:
        data = f.read()
    
    extractor = DocxExtractor()
    raw_blocks, warnings = extractor.extract(data, "sample.docx")
    
    assert len(raw_blocks) == 3
    assert raw_blocks[0].type == "heading"
    assert raw_blocks[0].text == "Chapter 1"
    assert raw_blocks[1].type == "paragraph"
    assert "soft\u00ADhyphen" in raw_blocks[1].text
    assert raw_blocks[2].type == "table_cell"
    assert raw_blocks[2].text == "Table cell content"
    
    norm_blocks = run_normalization_pipeline(raw_blocks)
    assert norm_blocks[0].position_hint.chapter == 1
    assert norm_blocks[1].text == "This is a test paragraph with a softhyphen and line wrapexample."

def test_pdf_extractor():
    with open(os.path.join(FIXTURES_DIR, "sample.pdf"), "rb") as f:
        data = f.read()
        
    extractor = PdfExtractor()
    raw_blocks, warnings = extractor.extract(data, "sample.pdf")
    
    # "Running Header" should be stripped because it appears on both pages at same Y
    text = " ".join(b.text for b in raw_blocks)
    assert "Running Header" not in text
    assert "This is a simple PDF paragraph." in text
    assert "Second page content." in text

def test_epub_extractor():
    with open(os.path.join(FIXTURES_DIR, "sample.epub"), "rb") as f:
        data = f.read()
        
    extractor = EpubExtractor()
    raw_blocks, warnings = extractor.extract(data, "sample.epub")
    
    assert len(raw_blocks) == 2
    assert raw_blocks[0].type == "heading"
    assert raw_blocks[0].text == "EPUB Heading"
    assert raw_blocks[1].type == "paragraph"
    assert "zero\u200Bwidth" in raw_blocks[1].text
    
    norm_blocks = run_normalization_pipeline(raw_blocks)
    assert "zerowidth" in norm_blocks[1].text

def test_indd_extractor():
    with open(os.path.join(FIXTURES_DIR, "sample.idml"), "rb") as f:
        data = f.read()
        
    extractor = InddExtractor()
    raw_blocks, warnings = extractor.extract(data, "sample.idml")
    
    assert len(raw_blocks) == 2
    assert raw_blocks[0].type == "heading"
    assert raw_blocks[0].text == "IDML Heading"
    assert raw_blocks[1].type == "paragraph"
    assert raw_blocks[1].text == "IDML paragraph."
