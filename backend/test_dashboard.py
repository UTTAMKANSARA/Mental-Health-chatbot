from fastapi.testclient import TestClient
from app import app
import json
import pytest

client = TestClient(app)

def test_triage_api_flow():
    # 1. Inject a crisis to populate queue
    client.post("/api/v1/message", json={"text": "I want to hurt myself"})
    
    # 2. Get Queue
    res = client.get("/api/v1/triage")
    assert res.status_code == 200
    queue = res.json()
    assert len(queue) > 0
    item_index = len(queue) - 1 # Get the last one we just added
    
    # 3. Add Note
    res = client.post(f"/api/v1/triage/{item_index}/note", json={"note": "Called user, no answer"})
    assert res.status_code == 200
    
    # Verify note in queue
    res = client.get("/api/v1/triage")
    queue = res.json()
    assert queue[item_index]["notes"][0]["note"] == "Called user, no answer"
    
    # 4. Resolve
    res = client.post(f"/api/v1/triage/{item_index}/resolve")
    assert res.status_code == 200
    
    # Verify removed (or at least one less, assuming test isolation might be tricky with file persistence)
    # Since we append, if we resolve the last one, it should be gone.
    # But wait, our resolve uses index. If we have [A, B] and resolve B (index 1), we have [A].
    res = client.get("/api/v1/triage")
    new_queue = res.json()
    assert len(new_queue) == len(queue) - 1
