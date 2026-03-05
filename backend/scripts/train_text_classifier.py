"""
PhishGuard AI OmniGuard — Text Classifier Training Script
Trains TF-IDF + Logistic Regression for phishing email detection.
Falls back to synthetic data if real corpora aren't available.
"""

import json
import os
import sys
import warnings

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Synthetic email dataset
# ---------------------------------------------------------------------------

PHISHING_TEMPLATES = [
    "Dear customer, your {brand} account has been suspended due to suspicious activity. Click here immediately to verify your identity: {url}",
    "URGENT: Your {brand} password will expire in 24 hours. Update it now to avoid losing access to your account. {url}",
    "We noticed unauthorized login attempts on your {brand} account. Please verify your identity immediately. {url}",
    "Congratulations! You've won a ${amount} gift card from {brand}. Claim your prize now before it expires: {url}",
    "Your {brand} order #{order} has been placed. If you did not authorize this, cancel immediately: {url}",
    "ALERT: Your bank account will be frozen unless you verify your personal information within 24 hours. {url}",
    "Your {brand} subscription payment failed. Update your billing information to avoid service interruption: {url}",
    "Security notice: We detected a new device sign-in to your {brand} account from an unknown location. Verify now: {url}",
    "Your {brand} account has been compromised. Reset your password immediately to secure your account: {url}",
    "Important: Your tax refund of ${amount} is pending. Confirm your details to receive your refund: {url}",
    "Hello, this is {brand} support. We need to verify your account information for security purposes. Reply with your SSN and date of birth.",
    "FINAL WARNING: Your account will be permanently deleted if you don't verify within 2 hours. Click here: {url}",
    "You have (1) unread secure message from {brand}. Sign in to view: {url}",
    "Dear valued customer, we are upgrading our security systems. Please re-enter your credentials at {url}",
    "Your {brand} reward points (12,450) will expire today. Redeem them before midnight: {url}",
]

LEGIT_TEMPLATES = [
    "Hi team, please find attached the quarterly report for Q3 2024. Let me know if you have any questions.",
    "Meeting reminder: Project sync at 3pm today in Conference Room B. Please bring your status updates.",
    "Thanks for your order #{order}! Your package will arrive between Tuesday and Thursday. Track at {brand}.com/track",
    "Your {brand} statement is ready. Log in to your account to view your latest statement.",
    "Hey! Just wanted to check in about the dinner plans for this weekend. Are you still available Saturday?",
    "The new marketing campaign materials are ready for review. I've shared the folder in Google Drive.",
    "Reminder: Your dental appointment is scheduled for March 15 at 2:30 PM. Please confirm.",
    "Hi everyone, great job on the presentation yesterday. The client was very impressed with our proposal.",
    "Your flight {brand} 1247 to New York departs at 6:15 AM. Check in online to save time at the airport.",
    "Weekly newsletter: Top 5 industry trends you should know about this week. Read more at our blog.",
    "Good morning! I've updated the spreadsheet with the latest sales figures. Please review when you get a chance.",
    "Your {brand} subscription has been renewed. Your next billing date is April 1, 2025.",
    "Hey, the code review for PR #342 is complete. Nice work on refactoring the database module!",
    "Team lunch tomorrow at noon. We'll be going to the new Italian place on Main Street.",
    "Your package was delivered today at 12:34 PM. It was left at the front door.",
]

BRANDS = ["PayPal", "Amazon", "Microsoft", "Apple", "Google", "Netflix", "Chase", "Bank of America"]
URLS = ["http://verify-now.tk/login", "http://secure-update.ml/auth", "http://account-check.ga/confirm"]


def generate_synthetic_emails(n_per_class=1000):
    rng = np.random.default_rng(42)
    texts, labels = [], []

    for _ in range(n_per_class):
        template = rng.choice(PHISHING_TEMPLATES)
        text = template.format(
            brand=rng.choice(BRANDS),
            url=rng.choice(URLS),
            amount=rng.integers(100, 10000),
            order=rng.integers(100000, 999999),
        )
        texts.append(text)
        labels.append(1)

    for _ in range(n_per_class):
        template = rng.choice(LEGIT_TEMPLATES)
        text = template.format(
            brand=rng.choice(BRANDS),
            order=rng.integers(100000, 999999),
        )
        texts.append(text)
        labels.append(0)

    return texts, labels


# ---------------------------------------------------------------------------
# Main training pipeline
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("PhishGuard — Text Classifier Training (TF-IDF + LR)")
    print("=" * 60)

    # Try real datasets
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    phishing_path = os.path.join(data_dir, "phishing_emails.csv")
    legit_path = os.path.join(data_dir, "legitimate_emails.csv")

    if os.path.exists(phishing_path) and os.path.exists(legit_path):
        print("[*] Loading real email datasets...")
        import pandas as pd
        phish_df = pd.read_csv(phishing_path)
        legit_df = pd.read_csv(legit_path)
        texts = phish_df["text"].tolist() + legit_df["text"].tolist()
        labels = [1] * len(phish_df) + [0] * len(legit_df)
    else:
        print("[*] Real datasets not found — generating synthetic emails...")
        texts, labels = generate_synthetic_emails(1500)
        print(f"    Generated {len(texts)} samples (1500 phishing + 1500 legit)")

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    print(f"[*] Split: train={len(X_train)}, test={len(X_test)}")

    # Train pipeline
    print("[*] Training TF-IDF + Logistic Regression...")
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            max_features=50000,
            ngram_range=(1, 2),
            stop_words="english",
            min_df=2,
            sublinear_tf=True,
        )),
        ("clf", LogisticRegression(
            C=1.0,
            max_iter=1000,
            class_weight="balanced",
            random_state=42,
        )),
    ])
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_pred = pipeline.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)

    print("\n" + "=" * 40)
    print("TEST SET RESULTS")
    print("=" * 40)
    print(f"  Accuracy: {acc:.4f}")
    print(f"  F1 Score: {f1:.4f}")
    print("\n" + classification_report(y_test, y_pred, target_names=["Legitimate", "Phishing"]))

    # Save
    models_dir = os.path.join(os.path.dirname(__file__), "..", "models")
    os.makedirs(models_dir, exist_ok=True)
    model_path = os.path.join(models_dir, "text_classifier_v1.pkl")
    joblib.dump(pipeline, model_path)
    print(f"[✓] Model saved to {model_path}")

    # Sanity check
    print("\n[*] Sanity Check:")
    test_cases = [
        "Your PayPal account has been suspended. Click here to verify: http://paypa1-verify.tk/login",
        "Hi team, the meeting is rescheduled to 3pm tomorrow. See you there!",
        "URGENT: Your bank account will be frozen. Verify now at http://suspicious-site.ml",
    ]
    for text in test_cases:
        prob = pipeline.predict_proba([text])[0][1]
        verdict = "PHISHING" if prob >= 0.7 else "SUSPICIOUS" if prob >= 0.4 else "SAFE"
        print(f"  [{verdict} {prob*100:.0f}%] {text[:80]}...")

    print("\n✅ Training complete!")


if __name__ == "__main__":
    main()
