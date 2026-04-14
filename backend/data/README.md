# Training data (required — CSV from Kaggle)

The backend **does not** ship built-in synthetic training data. Both models train **only** from your CSV files (or from saved `.joblib` files produced by a previous CSV train).

## Required files

| File | Purpose |
|------|---------|
| `url_training.csv` | Random Forest URL classifier |
| `email_training.csv` | Naive Bayes email/SMS classifier |

Path: `backend/data/` (or set `URL_TRAINING_CSV` / `EMAIL_TRAINING_CSV` to full paths).

**Minimum:** at least **20** usable rows per file, and **both classes** (e.g. legitimate + phishing, ham + spam).

## Why `google.com` showed as phishing before

That usually happens when:

1. The model was trained on data that **does not include** many benign, short URLs like major sites, so the forest mis-generalizes, or  
2. The CSV is **imbalanced** (mostly phishing), or  
3. Old **cached** `models/*.joblib` from an earlier run was still loaded.

**After adding good CSVs:** delete `backend/models/*.joblib` (or run with `FORCE_RETRAIN=1`) and retrain.

**Trusted-domain allowlist (default on):** URLs whose host is a known major site (e.g. `google.com`) are classified as **Legitimate** with a short explanation, to avoid obvious false positives. To use **only** the model (no allowlist):

```powershell
$env:DISABLE_TRUSTED_DOMAIN_ALLOWLIST="1"
python app.py
```

## URL CSV (`url_training.csv`)

Search Kaggle: `phishing url dataset`, `malicious urls`.

Columns auto-detected: URL-like (`url`, `link`, `website`, …) and label-like (`label`, `type`, `class`, …).

Example:

```text
url,label
https://evil-phish.example/login,1
https://wikipedia.org/wiki/Security,0
```

## Email CSV (`email_training.csv`)

Example: [SMS Spam Collection](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset) — often `v1` (ham/spam) and `v2` (text).

## Environment variables

| Variable | Meaning |
|----------|---------|
| `TRAINING_DATA_DIR` | Folder for CSVs (default: `backend/data`) |
| `URL_TRAINING_CSV` | Full path to URL CSV |
| `EMAIL_TRAINING_CSV` | Full path to email CSV |
| `FORCE_RETRAIN` | `1` = ignore saved `.joblib` and retrain from CSV |
| `DISABLE_TRUSTED_DOMAIN_ALLOWLIST` | `1` = do not use the major-site URL allowlist |

## First-time setup

1. Add both CSVs under `backend/data/`.  
2. Delete old weights: remove all `*.joblib` in `backend/models/` (recommended).  
3. From `backend/`:

```powershell
pip install -r requirements.txt
python train_models.py
python app.py
```

If CSVs are missing, `train_models.py` exits with an error; Flask may start in **degraded** mode (`GET /health` shows `models_ready: false`) and prediction endpoints return **503** with a message.
