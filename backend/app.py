import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from flask_cors import CORS

from ml.training_errors import TrainingDataError
from threat_models import ModelMetrics, ThreatModels

_MODEL_STATS_CACHE = None

def get_model_stats():
    global _MODEL_STATS_CACHE
    if _MODEL_STATS_CACHE is not None:
        return _MODEL_STATS_CACHE

    import pandas as pd
    import numpy as np
    import math
    import re
    import urllib.parse
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.svm import SVC
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.linear_model import LogisticRegression
    from sklearn.feature_extraction.text import TfidfVectorizer

    base_dir = os.path.dirname(os.path.abspath(__file__))
    url_path = os.path.join(base_dir, "data", "url_training.csv")
    email_path = os.path.join(base_dir, "data", "email_training.csv")

    stats = {"url_models": [], "email_models": [], "best_url_model": "", "best_email_model": ""}

    def calc_entropy(text):
        if not text: return 0
        entropy = 0
        for x in set(text):
            p_x = float(text.count(x))/len(text)
            if p_x > 0: entropy += - p_x * math.log(p_x, 2)
        return entropy

    def extract_url_features(url_series):
        features = []
        for url in url_series:
            url_str = str(url)
            length = len(url_str)
            num_dots = url_str.count('.')
            num_hyphens = url_str.count('-')
            num_slashes = url_str.count('/')
            has_https = 1 if url_str.lower().startswith('https') else 0
            parsed = urllib.parse.urlparse(url_str)
            netloc = parsed.netloc if parsed.netloc else parsed.path.split('/')[0]
            has_ip = 1 if re.match(r"(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}", netloc) else 0
            num_subdomains = max(0, netloc.count('.') - 1) if not has_ip else 0
            num_special = sum(1 for c in url_str if c in set('@?=&'))
            features.append([
                length, num_dots, num_hyphens, num_slashes,
                has_https, has_ip, num_subdomains, num_special
            ])
        return np.array(features)

    def standardize_label(val):
        if pd.isna(val): return None
        s = str(val).strip().lower()
        if s in ("1", "true", "yes", "phishing", "malicious", "spam", "bad", "attack"): return 1
        if s in ("0", "false", "no", "legitimate", "benign", "ham", "good", "safe", "normal"): return 0
        try: return int(float(s))
        except: return None

    # URL Models
    best_url_f1 = -1
    if os.path.exists(url_path):
        try:
            url_df = pd.read_csv(url_path, on_bad_lines='skip')
            url_col = None
            label_col = None
            for c in url_df.columns:
                cn = re.sub(r"[^a-z0-9]", "", c.lower())
                if 'url' in cn or 'link' in cn or 'website' in cn: url_col = c
                if 'label' in cn or 'type' in cn or 'class' in cn or 'phishing' in cn: label_col = c

            if url_col and label_col:
                url_df = url_df.dropna(subset=[url_col, label_col])
                X_urls = url_df[url_col]
                y_urls = url_df[label_col].apply(standardize_label)
                valid_idx = y_urls.notna() & X_urls.notna()
                X_urls = X_urls[valid_idx]
                y_urls = y_urls[valid_idx].astype(int)

                X_url_features = extract_url_features(X_urls)
                X_tr, X_te, y_tr, y_te = train_test_split(
                    X_url_features, y_urls, test_size=0.2, random_state=42, stratify=y_urls
                )

                url_models_dict = {
                    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
                    "Gradient Boosting": GradientBoostingClassifier(random_state=42),
                    "SVM": make_pipeline(
                        StandardScaler(),
                        SVC(kernel='rbf', probability=True, random_state=42),
                    ),
                }

                for name, model in url_models_dict.items():
                    try:
                        model.fit(X_tr, y_tr)
                        pred_te = model.predict(X_te)
                        acc = round(accuracy_score(y_te, pred_te)*100, 1)
                        prec = round(precision_score(y_te, pred_te, zero_division=0)*100, 1)
                        rec = round(recall_score(y_te, pred_te, zero_division=0)*100, 1)
                        f1 = round(f1_score(y_te, pred_te, zero_division=0)*100, 1)
                        stats["url_models"].append(
                            {"model": name, "accuracy": acc, "precision": prec, "recall": rec, "f1": f1}
                        )
                        if f1 > best_url_f1:
                            best_url_f1 = f1
                            stats["best_url_model"] = name
                    except Exception as model_error:
                        # Keep failed models visible in dashboard instead of silently disappearing.
                        stats["url_models"].append(
                            {
                                "model": name,
                                "accuracy": 0.0,
                                "precision": 0.0,
                                "recall": 0.0,
                                "f1": 0.0,
                                "error": str(model_error),
                            }
                        )
        except Exception as e:
            pass

    stats["deployed_url_model"] = "Random Forest"

    # Email Models
    best_email_f1 = -1
    if os.path.exists(email_path):
        try:
            email_df = pd.read_csv(email_path)
            email_df = email_df.dropna(subset=['Email Text', 'Email Type'])
            X_raw = email_df["Email Text"]
            y_raw = email_df["Email Type"]
            y_emails = y_raw.map({"Safe Email": 0, "Phishing Email": 1})
            valid_idx = y_emails.notna()
            X_raw = X_raw[valid_idx]
            y_emails = y_emails[valid_idx].astype(int)

            import string
            def preprocess_email(text):
                t = (text or "").lower()
                t = re.sub(r"https?://\S+|www\.\S+", " URL ", t)
                t = t.translate(str.maketrans({c: " " for c in string.punctuation}))
                return re.sub(r"\s+", " ", t).strip()

            processed_emails = [preprocess_email(t) for t in X_raw]
            vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=5000)
            X_emails = vectorizer.fit_transform(processed_emails)

            X_tr, X_te, y_tr, y_te = train_test_split(X_emails, y_emails, test_size=0.2, random_state=42)

            email_models_dict = {
                "Naive Bayes": MultinomialNB(),
                "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
                "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42)
            }

            for name, model in email_models_dict.items():
                model.fit(X_tr, y_tr)
                pred_te = model.predict(X_te)
                acc = round(accuracy_score(y_te, pred_te)*100, 1)
                prec = round(precision_score(y_te, pred_te, zero_division=0)*100, 1)
                rec = round(recall_score(y_te, pred_te, zero_division=0)*100, 1)
                f1 = round(f1_score(y_te, pred_te, zero_division=0)*100, 1)
                stats["email_models"].append({"model": name, "accuracy": acc, "precision": prec, "recall": rec, "f1": f1})
                if f1 > best_email_f1:
                    best_email_f1 = f1
                    stats["best_email_model"] = name
        except Exception as e:
            pass

    _MODEL_STATS_CACHE = stats
    return stats


def create_app() -> Flask:
    app = Flask(__name__)

    allow_origins = os.getenv("ALLOW_ORIGINS", "http://localhost:3000").split(",")
    CORS(app, resources={r"/*": {"origins": allow_origins}}, supports_credentials=True)

    models_dir = os.path.join(os.path.dirname(__file__), "models")
    threat_models = ThreatModels(models_dir=models_dir)
    models_ready = True
    training_error = None
    try:
        metrics = threat_models.load_or_train()
    except TrainingDataError as e:
        models_ready = False
        training_error = str(e)
        metrics = ModelMetrics(url_model_accuracy=0.0, email_model_accuracy=0.0)
        print(f"[Flask] Training data error (predictions disabled): {training_error}")

    # Simple in-memory counters for the dashboard.
    stats = {
        "phishing": 0,
        "legitimate": 0,
        "url_predictions": 0,
        "email_predictions": 0,
    }

    @app.get("/health")
    def health():
        return jsonify(
            {
                "status": "ok" if models_ready else "degraded",
                "time": datetime.now(timezone.utc).isoformat(),
                "models_ready": models_ready,
                "training_error": training_error,
                "url_model_accuracy": metrics.url_model_accuracy,
                "email_model_accuracy": metrics.email_model_accuracy,
            }
        )

    @app.post("/predict_url")
    def predict_url():
        payload = request.get_json(silent=True) or {}
        url = (payload.get("url") or "").strip()

        if len(url) < 5:
            return jsonify({"message": "Field 'url' is required"}), 400

        if not models_ready:
            return jsonify(
                {
                    "message": "Models are not trained. Add CSV files under backend/data/ "
                    "and restart (or run python train_models.py).",
                    "detail": training_error,
                }
            ), 503

        try:
            pred = threat_models.predict_url(url)
        except Exception as e:
            return jsonify({"message": f"URL prediction failed: {str(e)}"}), 500

        if pred.prediction == "Phishing":
            stats["phishing"] += 1
        else:
            stats["legitimate"] += 1
        stats["url_predictions"] += 1

        return jsonify(
            {
                "prediction": pred.prediction,
                "risk_score": pred.risk_score,
                "reasons": pred.reasons,
            }
        )

    @app.post("/predict_email")
    def predict_email():
        payload = request.get_json(silent=True) or {}
        email_text = (payload.get("email") or "").strip()

        if len(email_text) < 5:
            return jsonify({"message": "Field 'email' is required"}), 400

        if not models_ready:
            return jsonify(
                {
                    "message": "Models are not trained. Add CSV files under backend/data/ "
                    "and restart (or run python train_models.py).",
                    "detail": training_error,
                }
            ), 503

        try:
            pred = threat_models.predict_email(email_text)
        except Exception as e:
            return jsonify({"message": f"Email prediction failed: {str(e)}"}), 500

        if pred.category == "Phishing":
            stats["phishing"] += 1
        else:
            stats["legitimate"] += 1
        stats["email_predictions"] += 1

        return jsonify(
            {
                # Keep canonical fields in sync with frontend expectations.
                "category": pred.category,
                "confidence": pred.confidence,
                "proba_phishing": pred.proba_phishing,
                # Backward-compatible aliases for older clients.
                "result": pred.category,
                "model_used": "Random Forest",
            }
        )

    @app.get("/api/dashboard_stats")
    def dashboard_stats():
        return jsonify(
            {
                "phishing_vs_legitimate": {
                    "phishing": stats["phishing"],
                    "legitimate": stats["legitimate"],
                },
                "model_accuracy": {
                    "url_model_accuracy": metrics.url_model_accuracy,
                    "email_model_accuracy": metrics.email_model_accuracy,
                },
                "total_predictions": {
                    "url": stats["url_predictions"],
                    "email": stats["email_predictions"],
                    "overall": stats["url_predictions"] + stats["email_predictions"],
                },
            }
        )

    @app.get("/api/model-stats")
    def model_stats():
        return jsonify(get_model_stats())

    return app


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "").lower() in {"1", "true", "yes", "on"}
    app = create_app()
    app.run(host="0.0.0.0", port=port, debug=debug)

