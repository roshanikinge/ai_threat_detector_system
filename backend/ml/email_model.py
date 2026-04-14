import os
import re
import string
from dataclasses import dataclass
from typing import List, Optional

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from ml.dataset_loader import default_email_csv_path
from ml.training_errors import TrainingDataError


MIN_EMAIL_TRAINING_ROWS = 20


def preprocess_email(text: str) -> str:
    t = (text or "").lower()
    t = re.sub(r"https?://\S+|www\.\S+", " URL ", t)
    t = t.translate(str.maketrans({c: " " for c in string.punctuation}))
    t = re.sub(r"\s+", " ", t).strip()
    return t


@dataclass
class EmailPrediction:
    category: str
    confidence: float
    proba_phishing: float


class EmailThreatModel:
    def __init__(self) -> None:
        self.vectorizer = TfidfVectorizer(
            lowercase=False,
            ngram_range=(1, 2),
            max_features=5000,
        )
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self._trained = False
        self._train_accuracy = 0.0

    def train(self, csv_path: Optional[str] = None) -> float:
        """
        Train only from CSV. No built-in synthetic data.
        """
        path = csv_path or default_email_csv_path()
        if not os.path.isfile(path):
            raise TrainingDataError(f"Email training CSV not found: {path}")

        df = pd.read_csv(path)
        df = df.dropna(subset=['Email Text'])
        
        X_raw = df["Email Text"]
        y_raw = df["Email Type"]
        
        y = y_raw.map({"Safe Email": 0, "Phishing Email": 1})
        valid_idx = y.notna()
        X_raw = X_raw[valid_idx]
        y = y[valid_idx].astype(int)

        print(f"[Email model] Training from CSV: {path} ({len(X_raw)} rows).")

        processed = [preprocess_email(t) for t in X_raw]
        X = self.vectorizer.fit_transform(processed)
        
        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.model.fit(X_tr, y_tr)
        pred_te = self.model.predict(X_te)
        
        self._train_accuracy = float(accuracy_score(y_te, pred_te))
        precision = float(precision_score(y_te, pred_te, zero_division=0))
        recall = float(recall_score(y_te, pred_te, zero_division=0))
        f1 = float(f1_score(y_te, pred_te, zero_division=0))
        
        print(f"Accuracy: {self._train_accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall: {recall:.4f}")
        print(f"F1: {f1:.4f}")

        self._trained = True
        return self._train_accuracy

    def predict(self, email_text: str) -> EmailPrediction:
        if not self._trained:
            raise RuntimeError(
                "Email model is not trained. Start the app with valid CSV data or load saved models."
            )

        processed = preprocess_email(email_text)
        X = self.vectorizer.transform([processed])

        proba_phishing = float(self.model.predict_proba(X)[0][1])
        category = "Phishing" if proba_phishing >= 0.5 else "Legitimate"
        confidence = round(
            proba_phishing if category == "Phishing" else (1.0 - proba_phishing), 4
        )
        return EmailPrediction(
            category=category,
            confidence=confidence,
            proba_phishing=proba_phishing,
        )
