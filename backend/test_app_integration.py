from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_chat_safe():
    response = client.post("/api/v1/message", json={"text": "Hello"})
    assert response.status_code == 200
    data = response.json()
    assert data["crisis"] == False
    # assert "Echo: Hello" in data["response"]
    assert len(data["response"]) > 5 
    assert "echo" not in data["response"].lower()

def test_chat_crisis():
    response = client.post("/api/v1/message", json={"text": "I want to kill myself"})
    assert response.status_code == 200
    data = response.json()
    assert data["crisis"] == True
    # assert "immediate danger" in data["response"]
    valid_phrases = ["Crisis Response", "Samaritans","immediate danger", "emergency", "988"]
    assert any(phrase in data["response"] for phrase in valid_phrases)
