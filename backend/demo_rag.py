from rag import RAGRetriever

def demo():
    retriever = RAGRetriever()
    
    queries = [
        "help for panic attack",
        "I can't sleep",
        "what is cbt?",
        "grounding techniques",
        "emergency numbers india"
    ]
    
    print("--- RAG Demo ---\n")
    
    for q in queries:
        print(f"Query: '{q}'")
        results = retriever.retrieve(q, k=2)
        for i, res in enumerate(results):
            print(f"  Result {i+1} [{res['source']}]: {res['content'][:100]}...")
        print("-" * 30)

if __name__ == "__main__":
    demo()
