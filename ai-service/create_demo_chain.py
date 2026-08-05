import docx
import os
import json

os.makedirs("demo_files", exist_ok=True)

# V1: Baseline. No border. Sample size 300.
doc1 = docx.Document()
doc1.add_heading('Research Findings', 1)
doc1.add_paragraph('The sample size for this study was 300 participants.')
doc1.add_paragraph('This is some placeholder content for V1.')
doc1.save('demo_files/V1_Baseline.docx')

# V2: Editor. Sample size 450. Added an unexplained change.
doc2 = docx.Document()
doc2.add_heading('Research Findings', 1)
doc2.add_paragraph('The sample size for this study was 450 participants.')
doc2.add_paragraph('This is some placeholder content for V2, with extra unexplained info added.')
doc2.save('demo_files/V2_Editor.docx')

# V3: Final. Sample size 450. Added a table border.
doc3 = docx.Document()
doc3.add_heading('Research Findings', 1)
doc3.add_paragraph('The sample size for this study was 450 participants.')
doc3.add_paragraph('This is some placeholder content for V2, with extra unexplained info added.')
# Add a table to force a table border which docx_layout will detect as has_border=True
table = doc3.add_table(rows=1, cols=1)
table.style = 'Table Grid'
table.cell(0,0).text = 'A table cell'
doc3.save('demo_files/V3_Final.docx')

# Corrections list
corrections = [
    {
        "id": "C1",
        "description": "Update sample size 300 -> 450",
        "target_text": "sample size for this study was 450"
    }
]
with open('demo_files/corrections.json', 'w') as f:
    json.dump(corrections, f, indent=2)

print("Demo files created in demo_files/ directory.")
