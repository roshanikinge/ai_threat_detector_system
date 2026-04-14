import os
import math
import re
import urllib.parse
from time import time
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer

try:
    from tabulate import tabulate
    HAS_TABULATE = True
except ImportError:
    HAS_TABULATE = False

def calc_entropy(text):
    if not text:
        return 0
    entropy = 0
    for x in set(text):
        p_x = float(text.count(x))/len(text)
        if p_x > 0:
            entropy += - p_x * math.log(p_x, 2)
    return entropy

def extract_url_features(url_series):
    features = []
    
    high_risk_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq']
    special_chars = set('@?=&')
    
    for url in url_series:
        url_str = str(url)
        
        # 1. URL length
        length = len(url_str)
        # 2. Number of dots
        num_dots = url_str.count('.')
        # 3. Number of hyphens
        num_hyphens = url_str.count('-')
        # 4. Number of slashes
        num_slashes = url_str.count('/')
        # 5. Number of digits
        num_digits = sum(c.isdigit() for c in url_str)
        # 6. Has HTTPS (1 or 0)
        has_https = 1 if url_str.lower().startswith('https') else 0
        
        parsed = urllib.parse.urlparse(url_str)
        # Fallback to get netloc if scheme is missing
        netloc = parsed.netloc if parsed.netloc else parsed.path.split('/')[0]
        
        # 7. Has IP address (1 or 0)
        has_ip = 1 if re.match(r"(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}", netloc) else 0
        
        # 8. Number of subdomains
        num_dots_netloc = netloc.count('.')
        num_subdomains = max(0, num_dots_netloc - 1) if not has_ip else 0
        
        # 9. URL entropy
        entropy = calc_entropy(url_str)
        
        # 10. Length of domain name
        len_domain = len(netloc)
        
        # 11. Number of special chars (@, ?, =, &)
        num_special = sum(1 for c in url_str if c in special_chars)
        
        # 12. TLD is high risk -> 1, else 0
        tld_match = re.search(r'\.[a-z]{2,}$', netloc.lower())
        tld = tld_match.group(0) if tld_match else ''
        high_risk = 1 if tld in high_risk_tlds else 0
        
        features.append([
            length, num_dots, num_hyphens, num_slashes, num_digits, 
            has_https, has_ip, num_subdomains, entropy, 
            len_domain, num_special, high_risk
        ])
        
    return np.array(features)

def find_column(columns, candidates):
    # Normalized candidates search
    for cand in candidates:
        for col in columns:
            col_norm = re.sub(r"[^a-z0-9]", "", col.lower())
            cand_norm = re.sub(r"[^a-z0-9]", "", cand.lower())
            if cand_norm in col_norm:
                return col
    return None

def standardize_label(val):
    if pd.isna(val):
        return None
    s = str(val).strip().lower()
    if s in ("1", "true", "yes", "phishing", "malicious", "spam", "bad", "attack"):
        return 1
    if s in ("0", "false", "no", "legitimate", "benign", "ham", "good", "safe", "normal"):
        return 0
    try:
        return int(float(s))
    except:
        return None

def print_table(results):
    has_cv = any("CV_F1" in r for r in results)
    headers = ["Model", "Accuracy", "Precision", "Recall", "F1"]
    if has_cv:
        headers.append("CV F1")
    headers.append("Time(s)")
    if HAS_TABULATE:
        table_data = []
        for r in results:
            row = [
                r["Model"],
                f"{r['Accuracy']*100:.1f}%",
                f"{r['Precision']*100:.1f}%",
                f"{r['Recall']*100:.1f}%",
                f"{r['F1']*100:.1f}%",
            ]
            if has_cv:
                row.append(f"{r.get('CV_F1', 0)*100:.1f}%")
            row.append(f"{r['Time']:.2f}s")
            table_data.append(row)
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
    else:
        if has_cv:
            print(
                f"\n{'Model':<24} | {'Accuracy':<9} | {'Precision':<9} | "
                f"{'Recall':<8} | {'F1':<8} | {'CV F1':<8} | {'Time(s)':<8}"
            )
            print("-" * 100)
        else:
            print(
                f"\n{'Model':<20} | {'Accuracy':<9} | {'Precision':<9} | "
                f"{'Recall':<8} | {'F1':<8} | {'Time(s)':<8}"
            )
            print("-" * 75)
        for r in results:
            acc = f"{r['Accuracy']*100:.1f}%"
            prec = f"{r['Precision']*100:.1f}%"
            rec = f"{r['Recall']*100:.1f}%"
            f1 = f"{r['F1']*100:.1f}%"
            time_s = f"{r['Time']:.2f}s"
            if has_cv:
                cvf1 = f"{r.get('CV_F1', 0)*100:.1f}%"
                print(
                    f"{r['Model']:<24} | {acc:<9} | {prec:<9} | {rec:<8} | "
                    f"{f1:<8} | {cvf1:<8} | {time_s:<8}"
                )
            else:
                print(f"{r['Model']:<20} | {acc:<9} | {prec:<9} | {rec:<8} | {f1:<8} | {time_s:<8}")

def preprocess_email(text):
    import string
    t = (text or "").lower()
    t = re.sub(r"https?://\S+|www\.\S+", " URL ", t)
    t = t.translate(str.maketrans({c: " " for c in string.punctuation}))
    t = re.sub(r"\s+", " ", t).strip()
    return t

def cv_f1(model, X, y):
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(model, X, y, cv=cv, scoring="f1")
    return float(scores.mean())

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    url_path = os.path.join(base_dir, "data", "url_training.csv")
    email_path = os.path.join(base_dir, "data", "email_training.csv")
    
    best_url_model = "None"
    best_email_model = "None"

    print("─────────────────────────────────────")
    print("SECTION 1 — URL MODEL COMPARISON")
    print("─────────────────────────────────────")
    
    if os.path.exists(url_path):
        url_df = pd.read_csv(url_path, on_bad_lines='skip')
        print(f"Loaded URL data. Columns: {list(url_df.columns)}")
        
        url_col = find_column(url_df.columns, ['url', 'link', 'website', 'domain', 'uri'])
        label_col = find_column(url_df.columns, ['label', 'type', 'class', 'phishing', 'target'])
        
        if not url_col or not label_col:
            print("Could not detect URL or Label columns.")
        else:
            url_df = url_df.dropna(subset=[url_col, label_col])
            X_urls = url_df[url_col]
            y_urls = url_df[label_col].apply(standardize_label)
            
            valid_idx = y_urls.notna() & X_urls.notna()
            X_urls = X_urls[valid_idx]
            y_urls = y_urls[valid_idx].astype(int)
            
            print(f"Extracting features for {len(X_urls)} URLs...")
            X_url_features = extract_url_features(X_urls)
            
            X_tr, X_te, y_tr, y_te = train_test_split(
                X_url_features, y_urls, test_size=0.2, random_state=42, stratify=y_urls
            )

            url_models = {
                "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
                "Gradient Boosting": GradientBoostingClassifier(random_state=42),
                "SVM": SVC(kernel='rbf', probability=True, random_state=42)
            }
            
            url_results = []
            best_url_f1 = -1
            
            for name, model in url_models.items():
                start_time = time()
                model.fit(X_tr, y_tr)
                pred_te = model.predict(X_te)
                train_time = time() - start_time
                
                acc = accuracy_score(y_te, pred_te)
                prec = precision_score(y_te, pred_te, zero_division=0)
                rec = recall_score(y_te, pred_te, zero_division=0)
                f1 = f1_score(y_te, pred_te, zero_division=0)
                
                url_results.append({
                    "Model": name, "Accuracy": acc, "Precision": prec, 
                    "Recall": rec, "F1": f1, "Time": train_time,
                    "CV_F1": cv_f1(model, X_url_features, y_urls),
                })
                
                if f1 > best_url_f1:
                    best_url_f1 = f1
                    best_url_model = name
            
            print_table(url_results)
            print(f"\nWinning URL model: {best_url_model} (F1: {best_url_f1*100:.1f}%)")
    else:
        print("URL training data not found.")

    print("\n─────────────────────────────────────")
    print("SECTION 2 — EMAIL MODEL COMPARISON")
    print("─────────────────────────────────────")
    
    if os.path.exists(email_path):
        email_df = pd.read_csv(email_path)
        email_df = email_df.dropna(subset=['Email Text', 'Email Type'])
        
        X_raw = email_df["Email Text"]
        y_raw = email_df["Email Type"]
        y_emails = y_raw.map({"Safe Email": 0, "Phishing Email": 1})
        
        valid_idx = y_emails.notna()
        X_raw = X_raw[valid_idx]
        y_emails = y_emails[valid_idx].astype(int)
        
        print(f"Preprocessing {len(X_raw)} emails...")
        processed_emails = [preprocess_email(t) for t in X_raw]
        
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=5000)
        X_emails = vectorizer.fit_transform(processed_emails)
        
        X_tr, X_te, y_tr, y_te = train_test_split(X_emails, y_emails, test_size=0.2, random_state=42)
        
        email_models = {
            "Naive Bayes": MultinomialNB(),
            "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
            "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42)
        }
        
        email_results = []
        best_email_f1 = -1
        
        for name, model in email_models.items():
            start_time = time()
            model.fit(X_tr, y_tr)
            pred_te = model.predict(X_te)
            train_time = time() - start_time
            
            acc = accuracy_score(y_te, pred_te)
            prec = precision_score(y_te, pred_te, zero_division=0)
            rec = recall_score(y_te, pred_te, zero_division=0)
            f1 = f1_score(y_te, pred_te, zero_division=0)
            
            email_results.append({
                "Model": name, "Accuracy": acc, "Precision": prec, 
                "Recall": rec, "F1": f1, "Time": train_time
            })
            
            if f1 > best_email_f1:
                best_email_f1 = f1
                best_email_model = name
                
        print_table(email_results)
        print(f"\nWinning Email model: {best_email_model} (F1: {best_email_f1*100:.1f}%)")
    else:
        print("Email training data not found.")

    print("\n─────────────────────────────────────")
    print("SECTION 3 — SUMMARY")
    print("─────────────────────────────────────")
    
    url_pad = best_url_model.ljust(19)
    email_pad = best_email_model.ljust(19)
    
    summary = f"""
  ╔══════════════════════════════════════╗
  ║         FINAL RECOMMENDATION         ║
  ╠══════════════════════════════════════╣
  ║  URL model   → {url_pad}║
  ║  Email model → {email_pad}║
  ╚══════════════════════════════════════╝
    """
    print(summary)
    print("Screenshot this output for your project report")

if __name__ == "__main__":
    main()
