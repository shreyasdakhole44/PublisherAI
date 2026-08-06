import requests
import copy

print("Running pipeline to get base report...")
with open("ai-service/tests/fixtures/demo_set/V1_Author_Draft.docx", "rb") as v1:
    with open("ai-service/tests/fixtures/demo_set/V2_Editor_Pass.docx", "rb") as v2:
        with open("ai-service/tests/fixtures/demo_set/corrections_list.json", "rb") as corr:
            files = [
                ("files", ("V1.docx", v1, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")),
                ("files", ("V2.docx", v2, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")),
                ("corrections_file", ("corrections_list.json", corr, "application/json"))
            ]
            res = requests.post("http://localhost:8000/pipeline/run", files=files)
            report1 = res.json()

report2 = copy.deepcopy(report1)
report2['report_id'] = "REPORT_2_TEST"
report2['section_4_recommendation']['recommended_candidate'] = "CANDIDATE_Z"
report2['section_1_summary']['files_in_sequence'][0]['file_name'] = "Chain B Test.docx"

print("Exporting PDF 1...")
res1 = requests.post(f"http://localhost:8000/reports/{report1['report_id']}/export/pdf", json=report1)
print(f"PDF 1 size: {len(res1.content)}")

print("Exporting PDF 2...")
res2 = requests.post(f"http://localhost:8000/reports/{report2['report_id']}/export/pdf", json=report2)
print(f"PDF 2 size: {len(res2.content)}")

is_same = res1.content == res2.content
print("Are PDFs identical bytes?", is_same)
if is_same:
    print("BUG DETECTED: PDFs are identical.")

# Also test HTML
res3 = requests.post(f"http://localhost:8000/reports/{report1['report_id']}/export/html", json=report1)
res4 = requests.post(f"http://localhost:8000/reports/{report2['report_id']}/export/html", json=report2)
print("Are HTMLs identical?", res3.content == res4.content)
