import axios from 'axios';
import fs from 'fs';
import FormData from 'form-data';

async function run() {
    const formData = new FormData();
    formData.append('files', fs.createReadStream('ai-service/tests/fixtures/demo_set/V1_Author_Draft.docx'));
    formData.append('files', fs.createReadStream('ai-service/tests/fixtures/demo_set/V2_Editor_Pass.docx'));

    try {
        const response = await axios.post('http://localhost:8000/pipeline/run', formData, {
            headers: {
                ...formData.getHeaders(),
                'x-user-id': 'demo-user-123'
            }
        });
        console.log("SUCCESS:", response.status);
    } catch (err) {
        console.error("AXIOS ERROR:", err.response?.status, err.response?.data);
    }
}

run();
