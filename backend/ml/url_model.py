import os
import re
from dataclasses import dataclass
from typing import Any, List, Optional, Tuple

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

from ml.dataset_loader import default_url_csv_path, load_url_training_csv
from ml.training_errors import TrainingDataError
from ml.url_trust import is_trusted_registrable_domain, registrable_host, trusted_allowlist_enabled


MIN_URL_TRAINING_ROWS = 20

SUSPICIOUS_URL_TOKENS = [
    "verify",
    "verification",
    "account",
    "login",
    "signin",
    "password",
    "update",
    "security",
    "wallet",
    "bank",
    "payment",
    "invoice",
    "reward",
    "free",
    "support",
    "click",
    "suspended",
    "compromised",
    "credential",
    "auth",
    "session",
]

SUSPICIOUS_TLDS = {"zip", "top", "xyz", "click", "country", "men", "party", "win"}


def extract_url_features(url: str) -> Tuple[List[float], List[str]]:
    u = (url or "").strip()
    triggers: List[str] = []

    has_http = u.lower().startswith("http://")
    has_https = u.lower().startswith("https://")
    lowered = u.lower()

    has_ip = 1.0 if re.search(r"\b(\d{1,3}\.){3}\d{1,3}\b", lowered) else 0.0

    for tok in SUSPICIOUS_URL_TOKENS:
        if tok in lowered:
            triggers.append(tok)

    has_at_symbol = 1.0 if "@" in u else 0.0
    num_dots = float(u.count("."))
    num_hyphens = float(u.count("-"))
    num_digits = float(len(re.findall(r"\d", u)))
    length = float(len(u))
    digit_ratio = (num_digits / length) if length > 0 else 0.0

    num_slashes = float(u.count("/"))

    no_scheme = re.sub(r"^https?://", "", lowered)
    parts = [p for p in no_scheme.split("/") if p]
    path_depth = float(max(0, len(parts) - 1))

    tld = ""
    if "." in lowered:
        cleaned = lowered.split("?", 1)[0].split("#", 1)[0]
        tld = cleaned.rsplit(".", 1)[-1]
    tld_suspicious = 1.0 if tld in SUSPICIOUS_TLDS else 0.0

    has_http_instead_https = 1.0 if (has_http and not has_https) else 0.0

    features = [
        length,
        float(digit_ratio),
        num_dots,
        num_hyphens,
        num_slashes,
        path_depth,
        has_ip,
        has_http_instead_https,
        has_at_symbol,
        tld_suspicious,
    ]

    return features, triggers


@dataclass
class URLPrediction:
    prediction: str
    risk_score: float
    reasons: List[str]
    proba_phishing: float


class URLThreatModel:
    def __init__(self) -> None:
        self.model = RandomForestClassifier(
            n_estimators=220,
            random_state=42,
            class_weight="balanced",
        )
        self._trained = False
        self._train_accuracy = 0.0

    def train(self, csv_path: Optional[str] = None) -> float:
        """
        Train only from CSV (Kaggle export). No built-in synthetic data.
        """
        path = csv_path or default_url_csv_path()
        if not os.path.isfile(path):
            raise TrainingDataError(
                f"URL training CSV not found: {path}\n"
                "Place a Kaggle export at backend/data/url_training.csv "
                "or set URL_TRAINING_CSV to the full path. "
                "See backend/data/README.md."
            )
        try:
            urls, y = load_url_training_csv(path)
        except Exception as e:
            raise TrainingDataError(f"Failed to read URL CSV {path}: {e}") from e

        if len(urls) < MIN_URL_TRAINING_ROWS:
            raise TrainingDataError(
                f"URL CSV {path} has only {len(urls)} usable rows "
                f"(minimum {MIN_URL_TRAINING_ROWS}). Add more labeled URLs."
            )
        if len(np.unique(y)) < 2:
            raise TrainingDataError(
                f"URL CSV {path} must contain both classes (legitimate and phishing). "
                "Check your label column."
            )

        print(f"[URL model] Training from CSV: {path} ({len(urls)} rows).")

        X = []
        for u in urls:
            feats, _t = extract_url_features(u)
            X.append(feats)
        X = np.asarray(X, dtype=np.float32)

        if len(X) >= 50:
            try:
                X_tr, X_te, y_tr, y_te = train_test_split(
                    X, y, test_size=0.2, random_state=42, stratify=y
                )
            except ValueError:
                X_tr, X_te, y_tr, y_te = train_test_split(
                    X, y, test_size=0.2, random_state=42
                )
            self.model.fit(X_tr, y_tr)
            pred_te = self.model.predict(X_te)
            self._train_accuracy = float(accuracy_score(y_te, pred_te))
        else:
            self.model.fit(X, y)
            pred = self.model.predict(X)
            self._train_accuracy = float(accuracy_score(y, pred))

        self._trained = True
        return self._train_accuracy

    def predict(self, url: str) -> URLPrediction:
        if not self._trained:
            raise RuntimeError("URL model is not trained. Start the app with valid CSV data or load saved models.")

        host = registrable_host(url)
        if trusted_allowlist_enabled() and is_trusted_registrable_domain(host):
            return URLPrediction(
                prediction="Legitimate",
                risk_score=5.0,
                reasons=["Domain is in trusted allowlist."],
                proba_phishing=0.05,
            )

        feats, triggers = extract_url_features(url)
        X = np.asarray([feats], dtype=np.float32)

        proba = float(self.model.predict_proba(X)[0][1])
        pred_label = 1 if proba >= 0.5 else 0
        prediction = "Phishing" if pred_label == 1 else "Legitimate"

        risk_score = max(0.0, min(100.0, proba * 100.0))
        reasons = self._generate_reasons(url, feats, triggers, proba, pred_label)
        return URLPrediction(
            prediction=prediction,
            risk_score=round(risk_score, 2),
            reasons=reasons,
            proba_phishing=proba,
        )

    @staticmethod
    def _generate_reasons(
        url: str,
        feats: List[float],
        triggers: List[str],
        proba: float,
        pred_label: int,
    ) -> List[str]:
        (
            length,
            digit_ratio,
            num_dots,
            num_hyphens,
            num_slashes,
            path_depth,
            has_ip,
            has_http_instead_https,
            has_at_symbol,
            tld_suspicious,
        ) = feats

        reasons: List[str] = []

        if has_ip >= 0.5:
            reasons.append("Contains an IP address instead of a domain")
        if has_http_instead_https >= 0.5:
            reasons.append("Uses HTTP (not HTTPS), which is common in phishing links")
        if has_at_symbol >= 0.5:
            reasons.append("Uses the '@' pattern often seen in disguised URLs")
        if tld_suspicious >= 0.5:
            reasons.append("Uses a suspicious or high-risk TLD")
        if digit_ratio >= 0.18:
            reasons.append("Unusual digit density in the URL")
        if path_depth >= 4:
            reasons.append("Deep path structure can indicate redirected phishing content")
        if num_hyphens >= 6:
            reasons.append("Many hyphens can indicate obfuscation")

        if triggers:
            unique = []
            for t in triggers:
                if t not in unique:
                    unique.append(t)
            reasons.append("Contains suspicious tokens: " + ", ".join(unique[:4]))

        if not reasons:
            if pred_label == 1:
                reasons.append("High phishing probability from the Random Forest trained on your CSV")
            else:
                reasons.append("Low phishing probability relative to patterns in your CSV")

        return reasons[:5]
