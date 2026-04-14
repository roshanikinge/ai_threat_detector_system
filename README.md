# AI Cybersecurity Threat Detection System

Full-stack demo with:
- React frontend (JSX only, React Router)
- Python Flask backend (ML: RandomForest for URL, Multinomial Naive Bayes for Email)

## Folder structure

- `backend/`
  - `app.py` (Flask REST API)
  - `threat_models.py` (model load/train + prediction wrappers)
  - `ml/` (URL + Email feature extraction / model classes)
  - `data/` (**required** Kaggle CSVs for training — see `data/README.md`)
  - `models/` (saved model artifacts; auto-created)
  - `train_models.py` (force retrain from CSV)
  - `requirements.txt`
- `frontend/`
  - React app with pages:
    - `Login`, `SignUp`, `Home`, `URLDetection`, `EmailAnalysis`, `Dashboard`
  - Hacker-themed UI + charts

## Run the backend (Flask)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Backend will start on `http://localhost:5000`.

## Run the frontend (React)

```powershell
cd frontend
npm install
$env:REACT_APP_API_BASE_URL="http://localhost:5000"
npm start
```

Open `http://localhost:3000`.

## REST APIs

- `POST /predict_url`
  - Body: `{ "url": "https://example.com/login" }`
  - Returns: `{ prediction, risk_score, reasons }`
- `POST /predict_email`
  - Body: `{ "email": "email text..." }`
  - Returns: `{ category, confidence }`
- `GET /api/dashboard_stats`
  - Used by the Dashboard charts.

## Train from Kaggle CSV (required for new installs)

1. Download datasets from Kaggle (see `backend/data/README.md`).
2. Save as:
   - `backend/data/url_training.csv` — URL + label columns
   - `backend/data/email_training.csv` — text + label columns  
3. **Train** (pick one):
   - Run `python train_models.py` from `backend/` (recommended), **or**
   - Delete `backend/models/*.joblib` and start Flask (it will train on startup), **or**
   - Set `FORCE_RETRAIN=1` when starting Flask.

Without valid CSVs, training fails: use `GET /health` to see `models_ready` and prediction endpoints return **503** until data is fixed.

**Trusted URL allowlist:** Major sites (e.g. `google.com`) are treated as legitimate by default to avoid obvious false positives. Set `DISABLE_TRUSTED_DOMAIN_ALLOWLIST=1` to use only the model.

## Notes

- **URL model:** Random Forest on engineered URL features, trained **only** from your URL CSV (or loaded from `.joblib`).
- **Email model:** Multinomial Naive Bayes + `CountVectorizer`, trained **only** from your email CSV (or loaded from `.joblib`).

