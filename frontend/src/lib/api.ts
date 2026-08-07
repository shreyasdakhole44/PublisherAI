import axios from 'axios';

export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const runPipeline = async (files: File[], correctionsFile: File | null) => {
    const formData = new FormData();
    files.forEach((file) => {
        formData.append('files', file);
    });
    if (correctionsFile) {
        formData.append('corrections_file', correctionsFile);
    }

    const response = await fetch(`${API_URL}/pipeline/run`, {
        method: 'POST',
        body: formData,
        headers: {
            'x-user-id': localStorage.getItem('session_id') || 'demo-user-123'
        },
    });

    if (!response.ok) {
        let errorData;
        try {
            errorData = await response.json();
        } catch (e) {
            errorData = { detail: response.statusText };
        }
        const err: any = new Error("Request failed with status " + response.status);
        err.response = { data: errorData, status: response.status };
        throw err;
    }

    return await response.json();
};
