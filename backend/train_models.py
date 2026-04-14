"""
Force retrain URL + email models from CSV (if present) or synthetic data, then save to models/.
Run from the backend folder:

    python train_models.py
"""

import os
import sys

from ml.training_errors import TrainingDataError
from threat_models import ThreatModels


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(here, "models")
    tm = ThreatModels(models_dir=models_dir)
    try:
        m = tm.load_or_train(force_retrain=True)
    except TrainingDataError as e:
        print("Training failed:", e, file=sys.stderr)
        sys.exit(1)
    print(f"URL model accuracy:   {m.url_model_accuracy:.4f}")
    print(f"Email model accuracy: {m.email_model_accuracy:.4f}")
    print(f"Artifacts saved under: {models_dir}")


if __name__ == "__main__":
    main()
