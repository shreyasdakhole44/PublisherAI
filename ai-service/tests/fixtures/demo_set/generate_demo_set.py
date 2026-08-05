import os
import json
import zipfile
from docx import Document
from fpdf import FPDF

out_dir = os.path.dirname(os.path.abspath(__file__))

def create_idml(filename, texts):
    with zipfile.ZipFile(filename, 'w') as zf:
        xml_content = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Story>'
        for t in texts:
            xml_content += f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/Normal"><CharacterStyleRange><Content>{t}</Content></CharacterStyleRange></ParagraphStyleRange>\n'
        xml_content += '</Story>'
        zf.writestr('Stories/Story1.xml', xml_content)

if __name__ == "__main__":
    os.makedirs(out_dir, exist_ok=True)
    
    # V1
    doc1 = Document()
    doc1.add_heading('Chapter 1', level=1)
    doc1.add_paragraph('This is the author draft.')
    doc1.add_paragraph('We made a profit of $1,000 in 2021.') # Date typo
    doc1.add_paragraph('The afects of the storm were devastating.') # Typos
    doc1.add_heading('Chapter 2', level=1)
    doc1.add_paragraph('See section 4 for details.') 
    doc1.add_paragraph('Relocated paragraph that belongs elsewhere.')
    doc1.save(os.path.join(out_dir, 'V1_Author_Draft.docx'))

    # V2
    doc2 = Document()
    doc2.add_heading('Chapter 1', level=1)
    doc2.add_paragraph('This is the author draft.')
    doc2.add_paragraph('We made a profit of $10,000 in 2022.') # Fixed numeric and date
    doc2.add_paragraph('The effects of the storm were devastating.') # Fixed phrasing
    doc2.add_heading('Chapter 2', level=1)
    doc2.add_paragraph('Relocated paragraph that belongs elsewhere.') # Restructured
    doc2.add_paragraph('See section 4 for details.')
    doc2.save(os.path.join(out_dir, 'V2_Editor_Pass.docx'))

    # V3 PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Chapter 1", ln=1)
    pdf.cell(200, 10, txt="This is the author draft.", ln=1)
    pdf.cell(200, 10, txt="We made a profit of $1,000 in 2022.", ln=1) # Accidental reversion of $10,000 -> $1,000
    pdf.cell(200, 10, txt="The effects of the storm were devastating.", ln=1)
    pdf.cell(200, 10, txt="Chapter 2", ln=1)
    pdf.cell(200, 10, txt="Relocated paragraph that belongs elsewhere.", ln=1)
    pdf.cell(200, 10, txt="See section 4 for details.", ln=1)
    pdf.output(os.path.join(out_dir, 'V3_Typeset_Proof.pdf'))

    # V4_A IDML
    texts_a = [
        "Chapter 1",
        "This is the author draft.",
        "We made a profit of $10,000 in 2022.", # All fixes applied
        "The effects of the storm were devastating.",
        "Chapter 2",
        "Relocated paragraph that belongs elsewhere.",
        "See section 5 for details." # Fix applied for section 4 -> 5
    ]
    create_idml(os.path.join(out_dir, 'V4_Printer_Candidate_A.idml'), texts_a)

    # V4_B IDML
    texts_b = [
        "Chapter 1",
        "This is the author draft.",
        "We made a profit of $10,000 in 2021.", # Unexplained date change reverting to 2021
        "The effects of the storm were devastating.",
        "Chapter 2",
        "Relocated paragraph that belongs elsewhere.",
        "See section 4 for details." # Missing correction (section 4 -> 5)
    ]
    create_idml(os.path.join(out_dir, 'V4_Printer_Candidate_B.idml'), texts_b)
    
    # Corrections List
    corrections = [
        {"id": "C1", "description": "Fix profit typo", "target_text": "$10,000", "context_hint": "profit"},
        {"id": "C2", "description": "Fix date", "target_text": "2022", "context_hint": "profit"},
        {"id": "C3", "description": "Fix typo", "target_text": "effects", "context_hint": "storm"},
        {"id": "C4", "description": "Update section ref", "target_text": "section 5", "context_hint": "Chapter 2"},
        {"id": "C5", "description": "Too short term", "target_text": "a", "context_hint": ""}
    ]
    
    with open(os.path.join(out_dir, 'corrections_list.json'), 'w') as f:
        json.dump(corrections, f, indent=2)

    print("Demo dataset generated successfully in", out_dir)
