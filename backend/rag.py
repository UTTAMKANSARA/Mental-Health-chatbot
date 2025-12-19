import faiss
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer
import os

KB_DIR = 'kb' # Assumed relative to running script, needs care with paths in prod
INDEX_FILE = os.path.join(os.path.dirname(__file__), 'kb/index.faiss')
METADATA_FILE = os.path.join(os.path.dirname(__file__), 'kb/metadata.pkl')
MODEL_NAME = 'all-MiniLM-L6-v2'

class RAGRetriever:
    def __init__(self):
        self.encoder = SentenceTransformer(MODEL_NAME)
        self.index = None
        self.metadata = None
        self.load_artifacts()

    def load_artifacts(self):
        if not os.path.exists(INDEX_FILE) or not os.path.exists(METADATA_FILE):
            print("RAG Index or Metadata not found. Please run build_index.py.")
            return

        self.index = faiss.read_index(INDEX_FILE)
        with open(METADATA_FILE, 'rb') as f:
            self.metadata = pickle.load(f)

    def retrieve(self, query: str, k: int = 3):
        if not self.index:
            return []

        query_vector = self.encoder.encode([query]).astype('float32')
        distances, indices = self.index.search(query_vector, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1: continue
            doc = self.metadata['documents'][idx]
            filename = self.metadata['filenames'][idx]
            score = float(distances[0][i])
            results.append({
                'content': doc,
                'source': filename,
                'score': score
            })
            
        return results

# Singleton instance to be used by app
# retriever = RAGRetriever()
