import joblib
import os
from sentence_transformers import SentenceTransformer

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models/intent_model.pkl')
ENCODER_NAME = 'all-MiniLM-L6-v2'

class NLUEngine:
    def __init__(self):
        self.model = None
        self.encoder = None
        self.load_model()

    def load_model(self):
        if not os.path.exists(MODEL_PATH):
            print(f"NLU Model not found at {MODEL_PATH}")
            return
        
        try:
            self.model = joblib.load(MODEL_PATH)
            self.encoder = SentenceTransformer(ENCODER_NAME)
        except Exception as e:
            print(f"Error loading NLU model: {e}")

    def predict_intent(self, text: str) -> str:
        if not self.model or not self.encoder:
            return "unknown"
            
        embedding = self.encoder.encode([text])
        prediction = self.model.predict(embedding)[0]
        return prediction
