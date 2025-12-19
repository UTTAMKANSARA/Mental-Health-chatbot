import joblib
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

def evaluate():
    print("Loading artifacts...")
    clf = joblib.load('models/intent_model.pkl')
    encoder = SentenceTransformer('all-MiniLM-L6-v2')
    
    # Load data again (ideally we'd have a separate test set file, but splitting again for demo)
    df = pd.read_csv('data/nlu_seed.csv')
    
    print("Running predictions on full dataset...")
    embeddings = encoder.encode(df['text'].tolist())
    predictions = clf.predict(embeddings)
    
    print("\nClassification Report:")
    report = classification_report(df['intent'], predictions)
    print(report)

    # Manual test examples
    examples = [
        "I feel terrible and want to end it",
        "Help me relax for sleep",
        "Is there a real person I can talk to?",
        "Do you save my chats?",
        "Whats the weather in London"
    ]
    
    print("\nExample Predictions:")
    for ex in examples:
        emb = encoder.encode([ex])
        pred = clf.predict(emb)[0]
        probs = clf.predict_proba(emb)[0]
        max_prob = max(probs)
        print(f"Text: '{ex}' -> Intent: {pred} (Conf: {max_prob:.2f})")

if __name__ == "__main__":
    evaluate()
