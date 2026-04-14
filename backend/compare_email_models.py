import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import os

from ml.email_model import preprocess_email
from ml.dataset_loader import default_email_csv_path

def main():
    path = default_email_csv_path()
    if not os.path.isfile(path):
        print(f"Error: Email training CSV not found at {path}")
        return

    # 1. Load Data
    df = pd.read_csv(path)
    df = df.dropna(subset=['Email Text'])
    
    X_raw = df["Email Text"]
    y_raw = df["Email Type"]
    
    y = y_raw.map({"Safe Email": 0, "Phishing Email": 1})
    valid_idx = y.notna()
    X_raw = X_raw[valid_idx]
    y = y[valid_idx].astype(int)

    # 2. Preprocess
    print("Preprocessing data...")
    processed_texts = [preprocess_email(t) for t in X_raw]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=5000)
    X = vectorizer.fit_transform(processed_texts)

    # 3. Split
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

    # 4. Define Models
    models = {
        "Naive Bayes": MultinomialNB(),
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42)
    }

    results = []

    # Train & Evaluate
    for name, model in models.items():
        model.fit(X_tr, y_tr)
        pred_te = model.predict(X_te)
        
        acc = accuracy_score(y_te, pred_te)
        prec = precision_score(y_te, pred_te, zero_division=0)
        rec = recall_score(y_te, pred_te, zero_division=0)
        f1 = f1_score(y_te, pred_te, zero_division=0)
        
        results.append({
            "Model": name,
            "Accuracy": acc,
            "Precision": prec,
            "Recall": rec,
            "F1": f1
        })

    # 5. Print Comparison Table
    print("\nModel               Accuracy  Precision  Recall  F1")
    print("──────────────────────────────────────────────────")
    
    best_model = None
    best_f1 = -1
    
    for res in results:
        model_name = res["Model"].ljust(19)
        acc_str = f"{res['Accuracy']*100:.1f}%".ljust(10)
        prec_str = f"{res['Precision']*100:.1f}%".ljust(11)
        rec_str = f"{res['Recall']*100:.1f}%".ljust(8)
        f1_str = f"{res['F1']*100:.1f}%"
        
        print(f"{model_name} {acc_str}{prec_str}{rec_str}{f1_str}")
        
        if res["F1"] > best_f1:
            best_f1 = res["F1"]
            best_model = res["Model"]

    # 6. Conclusion
    print(f"\n{best_model} won because it achieved the highest F1 score ({best_f1*100:.1f}%), effectively balancing precision and recall.")

if __name__ == "__main__":
    main()
