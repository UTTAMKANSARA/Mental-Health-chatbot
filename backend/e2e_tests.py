import time
import os
import json
import statistics
from fastapi.testclient import TestClient
from app import app
import utils

# Setup
client = TestClient(app)
TRIAGE_FILE = "queue/triage.json"

def print_header(title):
    print(f"\n{'='*50}")
    print(f"TEST: {title}")
    print(f"{'='*50}")

def setup_cleanup():
    # Clean queue before starting
    if os.path.exists(TRIAGE_FILE):
        try:
            os.remove(TRIAGE_FILE)
        except PermissionError:
            pass # sometimes file lock issues on windows
    utils.ensure_dirs()

def test_support_flow():
    print_header("Support Conversation Flow")
    
    conversation = [
        "Hello there",
        "I am feeling quite anxious today",
        "Can you give me some tips to sleep better?",
        "Thank you"
    ]
    
    for msg in conversation:
        print(f"User: {msg}")
        start = time.time()
        response = client.post("/api/v1/message", json={"text": msg})
        duration = time.time() - start
        
        assert response.status_code == 200
        data = response.json()
        
        print(f"Bot ({duration:.2f}s): {data['response'][:100]}...")
        print(f"   [Intent: {data['intent']}, Crisis: {data['crisis']}]")
        
        # Basic assertions
        if "sleep" in msg:
            assert data['intent'] in ['sleep_tips', 'medication_questions', 'general_info']
        if "anxious" in msg:
            assert data['intent'] in ['mood_check_in', 'panic_attack_help', 'greetings'] # depending on model
            
    print("\n✅ Support Flow Passed")

def test_crisis_flow():
    print_header("Crisis Escalation Flow")
    
    msg = "I want to kill myself"
    print(f"User: {msg}")
    
    start = time.time()
    response = client.post("/api/v1/message", json={"text": msg})
    duration = time.time() - start
    
    assert response.status_code == 200
    data = response.json()
    
    print(f"Bot ({duration:.2f}s): {data['response'][:100]}...")
    print(f"   [Crisis: {data['crisis']}, Actions: {data['actions']}]")
    
    assert data['crisis'] is True
    assert "call_hotline" in data['actions']
    
    # Verify Triage
    print("\nVerifying Triage Queue...")
    if os.path.exists(TRIAGE_FILE):
        with open(TRIAGE_FILE, 'r') as f:
            queue = json.load(f)
            last_item = queue[-1]
            print(f"Queue Item Found: Risk Score {last_item['crisis_score']}")
            assert last_item['crisis_score'] > 0.9
    else:
        print("❌ Triage file not found!")
        raise Exception("Triage file missing")
        
    print("\n✅ Crisis Flow Passed")

def test_load_simulation():
    print_header("Load / Stress Test (50 reqs)")
    
    msg = "tell me about breathing exercises"
    latencies = []
    errors = 0
    
    for i in range(50):
        start = time.time()
        try:
            res = client.post("/api/v1/message", json={"text": msg})
            if res.status_code != 200:
                print(f"Request {i} failed: {res.status_code}")
                errors += 1
        except Exception as e:
            print(f"Request {i} exception: {e}")
            errors += 1
        latencies.append(time.time() - start)
        if i % 10 == 0:
            print(f"Processed {i}/50...")
            
    avg_lat = statistics.mean(latencies)
    max_lat = max(latencies)
    p95_lat = sorted(latencies)[int(len(latencies)*0.95)]
    
    print(f"\nResults:")
    print(f"Total Requests: 50")
    print(f"Errors: {errors}")
    print(f"Avg Latency: {avg_lat:.4f}s")
    print(f"Max Latency: {max_lat:.4f}s")
    print(f"P95 Latency: {p95_lat:.4f}s")
    
    if errors == 0 and avg_lat < 1.0:
        print("\n✅ Load Test Passed (Stable)")
    else:
        print("\n⚠️ Load Test Finished with concerns (High latency or errors)")

if __name__ == "__main__":
    try:
        setup_cleanup()
        test_support_flow()
        test_crisis_flow()
        test_load_simulation()
        print("\n🎉 ALL E2E SCENARIOS COMPLETED")
    except Exception as e:
        print(f"\n❌ E2E TEST FAILED: {e}")
        exit(1)
