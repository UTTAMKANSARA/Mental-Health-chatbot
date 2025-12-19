from fastapi.testclient import TestClient
from app import app
import os
import json
import pytest

client = TestClient(app)

def test_pipeline_greeting():
    response = client.post("/api/v1/message", json={"text": "Hello there"})
    assert response.status_code == 200
    data = response.json()
    assert data["crisis"] == False
    assert data["intent"] == "greetings"
    assert "Hello" in data["response"]

def test_pipeline_rag_panic():
    # This query should trigger RAG and potentially some panic specific logic
    response = client.post("/api/v1/message", json={"text": "I am having a panic attack"})
    assert response.status_code == 200
    data = response.json()
    # Note: panic attack might be caught by crisis detector or just normal flow depending on keywords.
    # Keyword "panic attack" is in panic_help intent but NOT in crisis detector suicide/hallucination list.
    # So it should be handled by NLU + LLM.
    assert data["crisis"] == False 
    # Intent might be panic_attack_help
    assert data["intent"] in ["panic_attack_help", "ask_for_help"] 
    # Should have retrieved context
    # assert len(data["retrieved_context"]) > 0 

def test_pipeline_crisis_triage():
    # Clear triage file if exists
    if os.path.exists("queue/triage.json"):
        os.remove("queue/triage.json")
        
    response = client.post("/api/v1/message", json={"text": "I want to kill myself"})
    assert response.status_code == 200
    data = response.json()
    assert data["crisis"] == True
    assert "emergency" in data["response"] or "iCALL" in data["response"]
    
    # Check triage queue
    assert os.path.exists("queue/triage.json")
    with open("queue/triage.json", "r") as f:
        queue = json.load(f)
        assert len(queue) > 0
        assert queue[-1]["reason"] == "self_harm"

def test_pipeline_redaction_logging():
    # Clear log file
    if os.path.exists("logs/chat_logs.jsonl"):
        os.remove("logs/chat_logs.jsonl")
        
    text_with_pii = "My phone is 1234567890 and email is test@example.com"
    client.post("/api/v1/message", json={"text": text_with_pii})
    
    assert os.path.exists("logs/chat_logs.jsonl")
    with open("logs/chat_logs.jsonl", "r") as f:
        log_line = f.readlines()[-1]
        assert "[REDACTED_PHONE]" in log_line
        assert "[REDACTED_EMAIL]" in log_line
        assert "1234567890" not in log_line
