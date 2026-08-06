import requests
import json
import uuid

# Load a sample report
with open('ai-service/tests/demo_data/expected_report.json', 'r') as f:
    report1 = json.load(f)

report2 = json.loads(json.dumps(report1))

# Make them distinct
report1['report_id'] = f"rep_{uuid.uuid4().hex[:8]}"
report1['section_1_summary']['files_in_sequence'][0]['file_name'] = "Chain A Test.docx"
report1['section_4_recommendation']['recommended_candidate'] = "Candidate_A"

report2['report_id'] = f"rep_{uuid.uuid4().hex[:8]}"
report2['section_1_summary']['files_in_sequence'][0]['file_name'] = "Chain B Test.docx"
report2['section_4_recommendation']['recommended_candidate'] = "Candidate_B"

# Fetch PDF 1
res1 = requests.post("http://localhost:8000/export/pdf", json=report1)
with open("test_output_A.pdf", "wb") as f:
    f.write(res1.content)

# Fetch PDF 2
res2 = requests.post("http://localhost:8000/export/pdf", json=report2)
with open("test_output_B.pdf", "wb") as f:
    f.write(res2.content)

# Compare
is_same = res1.content == res2.content
print("Are PDFs identical bytes?", is_same)
if is_same:
    print("BUG DETECTED: The PDFs are identical despite different JSON inputs!")
else:
    print("The PDFs differ.")

# Also test HTML
res3 = requests.post("http://localhost:8000/export/html", json=report1)
res4 = requests.post("http://localhost:8000/export/html", json=report2)
print("Are HTML identical?", res3.content == res4.content)
