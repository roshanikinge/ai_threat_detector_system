import os
from dataclasses import dataclass
from typing import Dict

import joblib

from ml.email_model import EmailThreatModel, EmailPrediction
from ml.url_model import URLThreatModel, URLPrediction


@dataclass
class ModelMetrics:
    url_model_accuracy: float
    email_model_accuracy: float


class ThreatModels:
    def __init__(self, models_dir: str) -> None:
        self.models_dir = models_dir
        self.url_model = URLThreatModel()
        self.email_model = EmailThreatModel()
        self.metrics = ModelMetrics(url_model_accuracy=0.0, email_model_accuracy=0.0)

    def _paths(self) -> Dict[str, str]:
        return {
            "url_model": os.path.join(self.models_dir, "url_model.joblib"),
            "email_model": os.path.join(self.models_dir, "email_model.joblib"),
            "email_vectorizer": os.path.join(self.models_dir, "email_vectorizer.joblib"),
            "metrics": os.path.join(self.models_dir, "metrics.joblib"),
        }

    def load_or_train(self, force_retrain: bool = False) -> ModelMetrics:
        os.makedirs(self.models_dir, exist_ok=True)
        p = self._paths()

        env_force = os.getenv("FORCE_RETRAIN", "").lower() in ("1", "true", "yes", "on")
        force_retrain = bool(force_retrain or env_force)

        if (
            not force_retrain
            and os.path.exists(p["url_model"])
            and os.path.exists(p["email_model"])
            and os.path.exists(p["email_vectorizer"])
            and os.path.exists(p["metrics"])
        ):
            self.url_model.model = joblib.load(p["url_model"])
            # Rebuild the wrapper trained flag and metrics.
            self.url_model._trained = True  # noqa: SLF001 (training wrapper)
            self.email_model.model = joblib.load(p["email_model"])
            self.email_model.vectorizer = joblib.load(p["email_vectorizer"])
            self.email_model._trained = True  # noqa: SLF001
            metrics = joblib.load(p["metrics"])
            self.metrics = ModelMetrics(
                url_model_accuracy=float(metrics["url_model_accuracy"]),
                email_model_accuracy=float(metrics["email_model_accuracy"]),
            )
            return self.metrics

        # Train from scratch.
        url_acc = self.url_model.train()
        email_acc = self.email_model.train()

        joblib.dump(self.url_model.model, p["url_model"])
        joblib.dump(self.email_model.model, p["email_model"])
        joblib.dump(self.email_model.vectorizer, p["email_vectorizer"])
        joblib.dump(
            {"url_model_accuracy": url_acc, "email_model_accuracy": email_acc},
            p["metrics"],
        )

        self.metrics = ModelMetrics(url_model_accuracy=url_acc, email_model_accuracy=email_acc)
        return self.metrics

    def predict_url(self, url: str) -> URLPrediction:
        return self.url_model.predict(url)

    def predict_email(self, email_text: str) -> EmailPrediction:
        return self.email_model.predict(email_text)

