"""
Load URL / email training data from CSV files (e.g. downloaded from Kaggle).
Training code uses these loaders only — there is no built-in synthetic dataset.

Expected layouts (auto-detected columns):
- URL CSV: a column named like url, link, website, uri + a label column
- Email CSV: a column named like text, message, body, email, sms, v2 + a label column

Label values accepted (case-insensitive): 0/1, true/false, phishing/legitimate,
malicious/benign, spam/ham, yes/no, etc.
"""

from __future__ import annotations

import os
import re
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd

# Default paths relative to backend root (parent of ml/)
_DEFAULT_DATA_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data"))


def _data_dir() -> str:
    return os.getenv("TRAINING_DATA_DIR", _DEFAULT_DATA_DIR)


def default_url_csv_path() -> str:
    return os.getenv("URL_TRAINING_CSV", os.path.join(_data_dir(), "url_training.csv"))


def default_email_csv_path() -> str:
    return os.getenv("EMAIL_TRAINING_CSV", os.path.join(_data_dir(), "email_training.csv"))


def _norm_col(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def _find_column(df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
    normalized = {_norm_col(c): c for c in df.columns}
    for cand in candidates:
        key = _norm_col(cand)
        if key in normalized:
            return normalized[key]
    for col in df.columns:
        if _norm_col(col) in {_norm_col(c) for c in candidates}:
            return col
    return None


def _label_to_binary(val) -> Optional[int]:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    if isinstance(val, (bool, np.bool_)):
        return 1 if val else 0
    s = str(val).strip().lower()
    if s in ("1", "true", "yes", "y", "phishing", "malicious", "spam", "bad", "phish", "attack"):
        return 1
    if s in ("0", "false", "no", "n", "legitimate", "benign", "ham", "good", "safe", "normal", "ok"):
        return 0
    try:
        v = int(float(s))
        return 1 if v == 1 else 0
    except (ValueError, TypeError):
        return None


def load_url_training_csv(path: str) -> Tuple[List[str], np.ndarray]:
    """
    Load URLs and binary labels (1=phishing, 0=legitimate) from CSV.
    """
    try:
        df = pd.read_csv(path, encoding="utf-8", on_bad_lines="skip")
    except TypeError:
        try:
            df = pd.read_csv(path, encoding="utf-8", error_bad_lines=False, warn_bad_lines=False)
        except TypeError:
            df = pd.read_csv(path, encoding="utf-8")
    if df.empty:
        return [], np.array([], dtype=np.int64)

    url_col = _find_column(
        df,
        ["url", "URL", "link", "website", "uri", "domain", "href", "site"],
    )
    label_col = _find_column(
        df,
        [
            "label",
            "type",
            "class",
            "phishing",
            "result",
            "category",
            "target",
            "is_phishing",
            "Label",
        ],
    )
    if not url_col or not label_col:
        raise ValueError(
            f"Could not detect URL and label columns in {path}. "
            f"Columns found: {list(df.columns)}. "
            "Add a URL column (e.g. url, link) and a label column (e.g. label, type)."
        )

    urls: List[str] = []
    labels: List[int] = []
    for _, row in df.iterrows():
        u = row[url_col]
        if pd.isna(u):
            continue
        u = str(u).strip()
        if len(u) < 4:
            continue
        lb = _label_to_binary(row[label_col])
        if lb is None:
            continue
        urls.append(u)
        labels.append(lb)

    return urls, np.asarray(labels, dtype=np.int64)


def load_email_training_csv(path: str) -> Tuple[List[str], np.ndarray]:
    """
    Load email/SMS text and binary labels (1=phishing/spam, 0=legitimate/ham).
    """
    try:
        df = pd.read_csv(path, encoding="utf-8", on_bad_lines="skip")
    except TypeError:
        try:
            df = pd.read_csv(path, encoding="utf-8", error_bad_lines=False, warn_bad_lines=False)
        except TypeError:
            df = pd.read_csv(path, encoding="utf-8")
    if df.empty:
        return [], np.array([], dtype=np.int64)

    text_col = _find_column(
        df,
        [
            "text",
            "message",
            "body",
            "email",
            "content",
            "sms",
            "v2",
            "mail",
            "subject_body",
            "Message",
        ],
    )
    label_col = _find_column(
        df,
        [
            "label",
            "type",
            "class",
            "category",
            "target",
            "v1",
            "spam",
            "Label",
        ],
    )
    if not text_col or not label_col:
        raise ValueError(
            f"Could not detect text and label columns in {path}. "
            f"Columns found: {list(df.columns)}. "
            "Add a text column (e.g. text, message, v2) and a label column (e.g. label, v1)."
        )

    texts: List[str] = []
    labels: List[int] = []
    for _, row in df.iterrows():
        t = row[text_col]
        if pd.isna(t):
            continue
        t = str(t).strip()
        if len(t) < 3:
            continue
        lb = _label_to_binary(row[label_col])
        if lb is None:
            continue
        texts.append(t)
        labels.append(lb)

    return texts, np.asarray(labels, dtype=np.int64)
