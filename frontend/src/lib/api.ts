import axios from 'axios';

const API_URL = 'http://localhost:8000';

export const runPipeline = async (files: File[], correctionsFile: File | null) => {
    const formData = new FormData();
    files.forEach((file) => {
        formData.append('files', file);
    });
    if (correctionsFile) {
        formData.append('corrections_file', correctionsFile);
    }

    const response = await axios.post(`${API_URL}/pipeline/run`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
            'x-user-id': localStorage.getItem('session_id') || 'demo-user-123'
        },
    });
    return response.data;
};
