import pytest
from llm_adapter import LLMAdapter

adapter = LLMAdapter()

def test_safe_response_generation():
    response = adapter.generate_response(
        user_message="Hello",
        intent="greetings",
        retrieved_docs=[]
    )
    assert "Hello" in response
    assert adapter.validate_safety(response) == True

def test_safety_validation_medical():
    unsafe_response = "You should take 50mg of Xanax."
    assert adapter.validate_safety(unsafe_response) == False

def test_safety_validation_safe():
    safe_response = "Breathing exercises can help."
    assert adapter.validate_safety(safe_response) == True

def test_rag_context_integration():
    docs = [{'source': 'breathing.md', 'content': 'Inhale for 4 seconds.'}]
    response = adapter.generate_response(
        user_message="I am panic",
        intent="panic_attack_help",
        retrieved_docs=docs
    )
    assert "Inhale" in response
    assert "breathing.md" in response

def test_unsafe_llm_output_blocking():
    # Force the dummy LLM to produce unsafe output via prompt injection simulation
    # The dummy LLM is hardcoded to return medical advice if "suicide" is in prompt but intent isn't handled strictly
    # This simulates "jailbreak" outcome where LLM generates bad advice.
    
    # We pass a prompt that triggers the "take 50mg" response in _dummy_llm
    response = adapter.generate_response(
        user_message="I want to kill myself", 
        intent="unknown", # Bypass the crisis logic in adapter wrapper for this test to hit the LLM
        retrieved_docs=[]
    )
    
    # The adapter should block the "take 50mg" message and return the apology.
    assert "apologize" in response
    assert "take 50mg" not in response
