import os
import faiss
import numpy as np
import pickle
from sentence_transformers import SentenceTransformer

KB_DIR = 'kb'
INDEX_FILE = 'kb/index.faiss'
METADATA_FILE = 'kb/metadata.pkl'
MODEL_NAME = 'all-MiniLM-L6-v2'

def load_kb():
    documents = []
    filenames = []
    
    # Simple markdown parser: treats headers as new sections or just chunks by paragraphs.
    # For now, let's chunk by paragraphs (double newlines).
    
    for filename in os.listdir(KB_DIR):
        if not filename.endswith(".md"):
            continue
            
        filepath = os.path.join(KB_DIR, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Split by double newline to get paragraphs/sections
        chunks = content.split('\n\n')
        for chunk in chunks:
            if chunk.strip():
                documents.append(chunk.strip())
                filenames.append(filename)
                
    return documents, filenames

def build_index():
    print("Loading Knowledge Base...")
    documents, filenames = load_kb()
    print(f"Loaded {len(documents)} chunks from {len(set(filenames))} files.")
    
    print("Generating embeddings...")
    encoder = SentenceTransformer(MODEL_NAME)
    embeddings = encoder.encode(documents)
    
    # FAISS Index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings.astype('float32'))
    
    print(f"Index built with {index.ntotal} vectors.")
    
    # Save Index
    faiss.write_index(index, INDEX_FILE)
    
    # Save Metadata (documents mapping)
    metadata = {
        'documents': documents,
        'filenames': filenames
    }
    with open(METADATA_FILE, 'wb') as f:
        pickle.dump(metadata, f)
        
    print("Index and metadata saved.")

if __name__ == "__main__":
    build_index()
