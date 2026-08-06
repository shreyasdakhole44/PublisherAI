import pytest
from fastapi.testclient import TestClient
import json
import sqlite3
import os

from main import app
from database import DB_PATH, init_db, save_report

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()
    # Insert dummy reports
    save_report("report-1", "user-A", {
        "section_7_version_matrix": {
            "rationale": "Test matrix",
            "per_version_scores": [{"version_id": "V1", "score": 90, "total_corrections": 5, "resolved_corrections": 5, "reverted_corrections": 0}]
        },
        "section_2_corrections": {
            "timeline_items": [{"id": "C1", "description": "Fix typo", "status": "resolved", "target_text": "hello"}]
        }
    })
    save_report("report-2", "user-B", {"dummy": "data"})
    yield
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

def test_assistant_ownership():
    # User A tries to fetch User B's report history
    response = client.get("/reports/report-2/assistant/history", headers={"x-user-id": "user-A"})
    assert response.status_code in [403, 404]

    # User B tries to fetch User A's report brief
    response = client.post("/reports/report-1/assistant/brief", headers={"x-user-id": "user-B"})
    assert response.status_code in [403, 404]

    # User A fetching User A's history works
    response = client.get("/reports/report-1/assistant/history", headers={"x-user-id": "user-A"})
    assert response.status_code == 200

def test_assistant_grounding_hallucination():
    # Test that the system prompt strictly prevents hallucination.
    # Note: this test requires the NVIDIA API key to be set.
    # Ask about correction C99 which doesn't exist in report-1.
    if not os.getenv("NVIDIA_API_KEY"):
        pytest.skip("NVIDIA_API_KEY not set")
        
    payload = {
        "message": "What is the status of correction C99?",
        "history": []
    }
    
    # We test the streaming endpoint but since we are using TestClient it will buffer or return a stream.
    # Let's collect chunks.
    with client.stream("POST", "/reports/report-1/assistant/chat", json=payload, headers={"x-user-id": "user-A"}) as response:
        assert response.status_code == 200
        full_text = ""
        for line in response.iter_lines():
            if line.startswith("data: "):
                data = json.loads(line[6:])
                if "content" in data:
                    full_text += data["content"]
                    
        # The assistant should deny knowledge of C99, not invent something.
        assert "C99" in full_text
        # Assert it doesn't just invent a status like "resolved" for C99
        assert "resolved" not in full_text.lower() or "not" in full_text.lower() or "no information" in full_text.lower()

def test_streaming_duplication():
    from assistant.service import generate_chat_response
    
    report_data = {
        "section_4_recommendation": {"headline_summary": "Test Verdict"}
    }
    
    if not os.getenv("NVIDIA_API_KEY"):
        pytest.skip("NVIDIA_API_KEY not set")
        
    chunks = list(generate_chat_response(report_data, [], new_message="Say 'Hello World' exactly once."))
    full_text = "".join(chunks)
    
    assert len(chunks) > 0
    assert "Hello World" in full_text
    # Basic duplication check: "HelloHello" should not be in the output
    assert "HelloHello" not in full_text
    
def test_grounding_reverted():
    if not os.getenv("NVIDIA_API_KEY"):
        pytest.skip("NVIDIA_API_KEY not set")
        
    payload = {
        "message": "Which corrections were reverted in Candidate B and what were they about?",
        "history": []
    }
    
    with client.stream("POST", "/reports/report-1/assistant/chat", json=payload, headers={"x-user-id": "user-A"}) as response:
        assert response.status_code == 200
        full_text = ""
        for line in response.iter_lines():
            if line.startswith("data: "):
                data = json.loads(line[6:])
                if "content" in data:
                    full_text += data["content"]
                    
        # report-1 mock data has no reverted corrections in its setup, so the LLM should acknowledge none were reverted.
        assert "none" in full_text.lower() or "no corrections" in full_text.lower() or "0" in full_text.lower()
