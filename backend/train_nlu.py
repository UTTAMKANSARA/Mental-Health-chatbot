import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
import os

def train():
    print("Loading data...")
    df = pd.read_csv('data/nlu_seed.csv')
    
    print(f"Data shape: {df.shape}")
    print(df['intent'].value_counts())

    print("Loading embedding model...")
    encoder = SentenceTransformer('all-MiniLM-L6-v2')
    
    print("Encoding sentences...")
    X = encoder.encode(df['text'].tolist())
    y = df['intent']

    print("Training model...")
    # Stratified split to ensure all classes are represented in train/test
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    clf = LogisticRegression(random_state=42, max_iter=1000)
    clf.fit(X_train, y_train)

    print("Evaluating...")
    y_pred = clf.predict(X_test)
    print(classification_report(y_test, y_pred))

    print("Saving model...")
    os.makedirs('models', exist_ok=True)
    joblib.dump(clf, 'models/intent_model.pkl')
    # We don't need to save the transformer if we load it by name, but saving the name is good practice
    # or just deterministic loading in app.
    
    print("Done.")

if __name__ == "__main__":
    train()
