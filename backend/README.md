# AI Cybersecurity Threat Detection (Flask)

## Run locally

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Backend starts on `http://localhost:5000`.

## APIs

- `POST /predict_url`
  - Body: `{ "url": "https://example.com" }`
  - Returns: `{ prediction, risk_score, reasons }`

- `POST /predict_email`
  - Body: `{ "email": "email text..." }`
  - Returns: `{ category, confidence }`

- `GET /api/dashboard_stats`
  - Used by the frontend Dashboard charts.

## Training from CSV (Kaggle)

See `data/README.md` for where to put `url_training.csv` and `email_training.csv`, which Kaggle datasets fit, and env vars (`URL_TRAINING_CSV`, `EMAIL_TRAINING_CSV`, `FORCE_RETRAIN`).

Force retrain and save models:

```powershell
python train_models.py
```

