"""
PhishGuard AI OmniGuard — URL Classifier Training Script
Trains XGBoost on PhishTank + Tranco datasets.
If real datasets are unavailable, generates a synthetic training set.
"""

import json
import os
import sys
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.ml.feature_extractor import URLFeatureExtractor

# ---------------------------------------------------------------------------
# Synthetic dataset generator (used when real CSVs are unavailable)
# ---------------------------------------------------------------------------

LEGIT_DOMAINS = [
    "google.com", "youtube.com", "facebook.com", "amazon.com", "wikipedia.org",
    "twitter.com", "instagram.com", "linkedin.com", "reddit.com", "netflix.com",
    "microsoft.com", "apple.com", "github.com", "stackoverflow.com", "walmart.com",
    "ebay.com", "cnn.com", "bbc.com", "nytimes.com", "zoom.us",
    "paypal.com", "chase.com", "bankofamerica.com", "wellsfargo.com", "adobe.com",
    "salesforce.com", "shopify.com", "spotify.com", "hulu.com", "dropbox.com",
    "slack.com", "notion.so", "trello.com", "stripe.com", "twitch.tv",
    "medium.com", "quora.com", "pinterest.com", "tumblr.com", "yelp.com",
]

PHISHING_PATTERNS = [
    "http://paypa1-secure.{tld}/login/verify",
    "http://amaz0n-billing.{tld}/account",
    "http://micros0ft-alert.{tld}/signin",
    "http://app1e-verify.{tld}/id",
    "http://g00gle-security.{tld}/auth",
    "http://faceb00k-login.{tld}/recover",
    "http://netf1ix-update.{tld}/billing",
    "http://chasebank-verify.{tld}/secure",
    "http://{ip}/paypal/login.php",
    "http://secure-update-{word}.{tld}/account",
    "http://verify-identity-{word}.{tld}/confirm",
    "http://account-suspended-{word}.{tld}/restore",
    "http://urgent-action-{word}.{tld}/now",
    "http://login-verify-{word}.{tld}/auth",
    "http://billing-update-{word}.{tld}/payment",
    "http://security-alert-{word}.{tld}/check",
    "http://password-reset-{word}.{tld}/change",
    "http://suspicious-activity-{word}.{tld}/review",
    "http://confirm-account-{word}.{tld}/validate",
    "http://free-gift-{word}.{tld}/claim",
]

RISKY_TLDS = ["tk", "ml", "ga", "cf", "gq", "xyz", "buzz", "top", "click", "link"]
FILLER_WORDS = ["user", "secure", "now", "today", "alert", "info", "help", "verify"]


def generate_synthetic_dataset(n_legit=2000, n_phish=2000):
    """Generate synthetic URLs for demo training."""
    rng = np.random.default_rng(42)

    # Legitimate URLs
    legit_urls = []
    for _ in range(n_legit):
        domain = rng.choice(LEGIT_DOMAINS)
        path = rng.choice(["", "/", "/about", "/login", "/products", "/contact",
                           "/search?q=test", "/news", "/blog", "/help"])
        scheme = rng.choice(["https://", "https://www."])
        legit_urls.append(f"{scheme}{domain}{path}")

    # Phishing URLs
    phish_urls = []
    for _ in range(n_phish):
        pattern = rng.choice(PHISHING_PATTERNS)
        tld = rng.choice(RISKY_TLDS)
        word = rng.choice(FILLER_WORDS)
        ip = f"{rng.integers(1,255)}.{rng.integers(1,255)}.{rng.integers(1,255)}.{rng.integers(1,255)}"
        url = pattern.format(tld=tld, word=word, ip=ip)
        phish_urls.append(url)

    urls = legit_urls + phish_urls
    labels = [0] * n_legit + [1] * n_phish
    return urls, labels


# ---------------------------------------------------------------------------
# Main training pipeline
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("PhishGuard — URL Classifier Training")
    print("=" * 60)

    # Try to load real datasets, fall back to synthetic
    phishtank_path = os.path.join(os.path.dirname(__file__), "..", "data", "phishtank.csv")
    tranco_path = os.path.join(os.path.dirname(__file__), "..", "data", "tranco.csv")

    if os.path.exists(phishtank_path) and os.path.exists(tranco_path):
        print("[*] Loading real datasets...")
        phish_df = pd.read_csv(phishtank_path)
        legit_df = pd.read_csv(tranco_path)
        phish_urls = phish_df["url"].dropna().tolist()[:50000]
        legit_urls = legit_df["url"].dropna().tolist()[:50000]
        urls = legit_urls + phish_urls
        labels = [0] * len(legit_urls) + [1] * len(phish_urls)
        print(f"    Legit: {len(legit_urls)}, Phishing: {len(phish_urls)}")
    else:
        print("[*] Real datasets not found — generating synthetic training data...")
        urls, labels = generate_synthetic_dataset(2000, 2000)
        print(f"    Generated {len(urls)} samples (2000 legit + 2000 phishing)")

    # Extract features
    print("[*] Extracting features...")
    extractor = URLFeatureExtractor()
    features = []
    valid_labels = []
    for i, url in enumerate(urls):
        try:
            feat = extractor.extract(url)
            features.append(feat)
            valid_labels.append(labels[i])
        except Exception:
            continue
        if (i + 1) % 500 == 0:
            print(f"    Processed {i + 1}/{len(urls)}")

    print(f"    Total valid samples: {len(features)}")

    # Convert to arrays
    feature_names = list(features[0].keys())
    X = np.array([[f[k] for k in feature_names] for f in features])
    y = np.array(valid_labels)

    # Split
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp
    )
    print(f"[*] Split: train={len(X_train)}, val={len(X_val)}, test={len(X_test)}")

    # Train XGBoost
    print("[*] Training XGBoost...")
    model = XGBClassifier(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.1,
        scale_pos_weight=1,
        use_label_encoder=False,
        eval_metric="logloss",
        random_state=42,
        verbosity=0,
    )
    model.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        verbose=False,
    )

    # Evaluate
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    fpr = ((y_pred == 1) & (y_test == 0)).sum() / (y_test == 0).sum()

    print("\n" + "=" * 40)
    print("TEST SET RESULTS")
    print("=" * 40)
    print(f"  Accuracy:  {acc:.4f}")
    print(f"  Precision: {prec:.4f}")
    print(f"  Recall:    {rec:.4f}")
    print(f"  F1 Score:  {f1:.4f}")
    print(f"  FPR:       {fpr:.4f}")
    print("\n" + classification_report(y_test, y_pred, target_names=["Legitimate", "Phishing"]))

    # Feature importances
    importances = model.feature_importances_
    sorted_idx = np.argsort(importances)[::-1]
    print("Top 10 Feature Importances:")
    for i in range(min(10, len(feature_names))):
        idx = sorted_idx[i]
        print(f"  {i+1}. {feature_names[idx]}: {importances[idx]:.4f}")

    # Save model
    models_dir = os.path.join(os.path.dirname(__file__), "..", "models")
    os.makedirs(models_dir, exist_ok=True)

    model_path = os.path.join(models_dir, "url_classifier_v1.pkl")
    joblib.dump(model, model_path)
    print(f"\n[✓] Model saved to {model_path}")

    # Save feature names
    names_path = os.path.join(models_dir, "url_feature_names.json")
    with open(names_path, "w") as f:
        json.dump(feature_names, f, indent=2)
    print(f"[✓] Feature names saved to {names_path}")

    # Quick sanity check
    print("\n[*] Sanity Check:")
    for test_url in ["http://paypa1-verify.tk/login", "https://google.com", "http://192.168.1.1/admin"]:
        feats = extractor.extract(test_url)
        feat_vec = np.array([[feats[k] for k in feature_names]])
        prob = model.predict_proba(feat_vec)[0][1]
        verdict = "PHISHING" if prob >= 0.7 else "SUSPICIOUS" if prob >= 0.4 else "SAFE"
        print(f"  {test_url} → {verdict} ({prob*100:.1f}%)")

    print("\n✅ Training complete!")


if __name__ == "__main__":
    main()
