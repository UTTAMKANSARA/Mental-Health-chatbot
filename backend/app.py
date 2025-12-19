from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List
import os

from crisis_detector import CrisisDetector
from nlu import NLUEngine
from rag import RAGRetriever
from llm_adapter import LLMAdapter
import utils

# Initialize Components
app = FastAPI(title="MindHealth Chatbot Backend")

# Mount Dashboard
# Ensure dashboard dir exists
os.makedirs(os.path.join(os.path.dirname(__file__), 'dashboard'), exist_ok=True)
app.mount("/dashboard", StaticFiles(directory="dashboard"), name="dashboard")

crisis_detector = CrisisDetector()
nlu_engine = NLUEngine()
rag_retriever = RAGRetriever()
llm_adapter = LLMAdapter()

# Ensure directories exist
utils.ensure_dirs()

class MessageRequest(BaseModel):
    text: str
    user_id: Optional[str] = "anonymous"

class MessageResponse(BaseModel):
    response: str
    crisis: bool
    intent: str
    retrieved_context: List[dict] = []
    actions: List[str] = []

class NoteRequest(BaseModel):
    note: str

@app.get("/health")
def health():
    return {"status": "ok"}

# --- Triage APIs ---
@app.get("/api/v1/triage")
def get_triage():
    return utils.get_triage_queue()

@app.post("/api/v1/triage/{index}/resolve")
def resolve_triage(index: int):
    success = utils.resolve_triage_item(index)
    if not success:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"status": "resolved"}

@app.post("/api/v1/triage/{index}/note")
def add_note(index: int, request: NoteRequest):
    success = utils.add_triage_note(index, request.note)
    if not success:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"status": "note added"}
# -------------------

@app.post("/api/v1/message", response_model=MessageResponse)
def chat(request: MessageRequest):
    """
    Orchestrated chat endpoint.
    Pipeline: Crisis -> NLU -> RAG -> LLM -> Safety -> Response
    """
    user_text = request.text
    
    # --- FIX START: Redact immediately for safety ---
    # We create a cleaned version now to use for ALL logging
    # Note: We still pass 'user_text' (raw) to the models (NLU/Crisis) 
    # so they can understand the context, but we LOG the 'cleaned_text'.
    cleaned_text = utils.redact_pii(user_text)
    # --- FIX END ---

    # 1. Crisis Detection
    crisis_result = crisis_detector.predict(user_text)
    
    if crisis_result['label'] == 'crisis':
        # Log and Triage
        triage_data = {
            "user_text": cleaned_text, # <--- CHANGED from user_text to cleaned_text
            "crisis_score": crisis_result['score'],
            "reason": crisis_result.get('reason', 'unknown'),
            "user_id": request.user_id
        }
        utils.log_message(triage_data)
        utils.push_to_triage(triage_data)
        
        # Load crisis script
        try:
            with open(os.path.join(os.path.dirname(__file__), 'safety/crisis_script.md'), 'r') as f:
                crisis_response = f.read()
        except:
            crisis_response = "I am concerned for your safety. Please contact emergency services immediately."

        return MessageResponse(
            response=crisis_response,
            crisis=True,
            intent="crisis",
            actions=["call_hotline", "connect_human"]
        )

    # 2. NLU Intent Classification
    intent = nlu_engine.predict_intent(user_text)
    
    # 3. RAG Retrieval (Context injection)
    retrieved_docs = []
    # Let's search if it's not a generic greeting
    if intent not in ['greetings', 'mood_check_in'] or len(user_text.split()) > 3:
         retrieved_docs = rag_retriever.retrieve(user_text, k=2)

    # 4. LLM Generation
    response_text = llm_adapter.generate_response(
        user_message=user_text,
        intent=intent,
        retrieved_docs=retrieved_docs
    )

    # 5. Logging
    log_data = {
        "user_text": cleaned_text, # <--- CHANGED from user_text to cleaned_text
        "bot_response": response_text,
        "intent": intent,
        "user_id": request.user_id
    }
    utils.log_message(log_data)

    return MessageResponse(
        response=response_text,
        crisis=False,
        intent=intent,
        retrieved_context=[{'source': d['source']} for d in retrieved_docs] 
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)









# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel
# from typing import Optional, List
# import os

# from crisis_detector import CrisisDetector
# from nlu import NLUEngine
# from rag import RAGRetriever
# from llm_adapter import LLMAdapter
# import utils

# # Initialize Components
# app = FastAPI(title="MindHealth Chatbot Backend")
# crisis_detector = CrisisDetector()
# nlu_engine = NLUEngine()
# rag_retriever = RAGRetriever()
# llm_adapter = LLMAdapter()

# # Ensure directories exist
# utils.ensure_dirs()

# class MessageRequest(BaseModel):
#     text: str
#     user_id: Optional[str] = "anonymous"

# class MessageResponse(BaseModel):
#     response: str
#     crisis: bool
#     intent: str
#     retrieved_context: List[dict] = []
#     actions: List[str] = []

# @app.get("/health")
# def health():
#     return {"status": "ok"}

# @app.post("/api/v1/message", response_model=MessageResponse)
# def chat(request: MessageRequest):
#     """
#     Orchestrated chat endpoint.
#     Pipeline: Crisis -> NLU -> RAG -> LLM -> Safety -> Response
#     """
#     user_text = request.text
    
#     # 1. Crisis Detection
#     crisis_result = crisis_detector.predict(user_text)
    
#     if crisis_result['label'] == 'crisis':
#         # Log and Triage
#         triage_data = {
#             "user_text": user_text,
#             "crisis_score": crisis_result['score'],
#             "reason": crisis_result.get('reason', 'unknown'),
#             "user_id": request.user_id
#         }
#         utils.log_message(triage_data)
#         utils.push_to_triage(triage_data)
        
#         # Load crisis script
#         # In a real app we might cache this, for now read file
#         try:
#             with open(os.path.join(os.path.dirname(__file__), 'safety/crisis_script.md'), 'r') as f:
#                 crisis_response = f.read()
#         except:
#             crisis_response = "I am concerned for your safety. Please contact emergency services immediately."

#         return MessageResponse(
#             response=crisis_response,
#             crisis=True,
#             intent="crisis",
#             actions=["call_hotline", "connect_human"]
#         )

#     # 2. NLU Intent Classification
#     intent = nlu_engine.predict_intent(user_text)
    
#     # 3. RAG Retrieval (Context injection)
#     # Only retrieve for informational intents to save resources/noise
#     retrieved_docs = []
#     searchable_intents = ['panic_attack_help', 'sleep_tips', 'medication_questions', 'grounding', 'general_info']
#     # Also search if intent is unknown or low confidence, or just always for V1
#     # Let's search if it's not a generic greeting
#     if intent not in ['greetings', 'mood_check_in'] or len(user_text.split()) > 3:
#          retrieved_docs = rag_retriever.retrieve(user_text, k=2)

#     # 4. LLM Generation
#     response_text = llm_adapter.generate_response(
#         user_message=user_text,
#         intent=intent,
#         retrieved_docs=retrieved_docs
#     )

#     # 5. Logging
#     log_data = {
#         "user_text": user_text,
#         "bot_response": response_text,
#         "intent": intent,
#         "user_id": request.user_id
#     }
#     utils.log_message(log_data)

#     return MessageResponse(
#         response=response_text,
#         crisis=False,
#         intent=intent,
#         retrieved_context=[{'source': d['source']} for d in retrieved_docs] # return minimal metadata to frontend
#     )

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)
