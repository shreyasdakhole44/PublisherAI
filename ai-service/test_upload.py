import requests

url = "http://127.0.0.1:8000/pipeline/run"

files = [
    ('files', ('doc1.docx', b'PK\x03\x04dummy1', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')),
    ('files', ('doc2.docx', b'PK\x03\x04dummy2', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')),
]

corrections_content = b'[{"id":"c1","description":"test","target_text":"test","category":"grammar"}]'

# Add the corrections_file
files.append(('corrections_file', ('corrections.json', corrections_content, 'application/json')))

print("Sending request...")
response = requests.post(url, files=files)
print("Status:", response.status_code)
try:
    data = response.json()
    print("Corrections Tracked:", data['section_2_corrections']['total_corrections'])
except Exception as e:
    print("Response text:", response.text)
