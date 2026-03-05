"""
PhishGuard AI OmniGuard — AI Content Detector Training Script
Trains SVM on stylometric features to distinguish human vs AI-generated text.
"""

import os
import sys
import warnings

import joblib
import numpy as np
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline

warnings.filterwarnings("ignore")


def extract_stylometric_features(text: str) -> dict:
    """Extract stylometric features for AI vs human classification."""
    sentences = [s.strip() for s in text.replace("!", ".").replace("?", ".").split(".") if s.strip()]
    words = text.split()
    if not sentences or not words:
        return {k: 0.0 for k in [
            "avg_sentence_length", "sentence_length_variance", "avg_word_length",
            "type_token_ratio", "punctuation_density", "function_word_ratio",
            "hapax_legomena_ratio", "avg_syllables_per_word",
        ]}

    sentence_lengths = [len(s.split()) for s in sentences]
    word_lengths = [len(w) for w in words]

    # Function words (common in English)
    function_words = {"the", "a", "an", "is", "are", "was", "were", "be", "been",
                      "being", "have", "has", "had", "do", "does", "did", "will",
                      "would", "could", "should", "may", "might", "can", "shall",
                      "to", "of", "in", "for", "on", "with", "at", "by", "from",
                      "it", "this", "that", "and", "but", "or", "not", "if", "as"}
    func_count = sum(1 for w in words if w.lower() in function_words)

    unique_words = set(w.lower() for w in words)
    hapax = sum(1 for w in unique_words if text.lower().split().count(w) == 1)
    punct_count = sum(1 for c in text if c in ".,;:!?\"'()-")

    return {
        "avg_sentence_length": np.mean(sentence_lengths),
        "sentence_length_variance": np.var(sentence_lengths) if len(sentences) > 1 else 0.0,
        "avg_word_length": np.mean(word_lengths),
        "type_token_ratio": len(unique_words) / len(words) if words else 0.0,
        "punctuation_density": punct_count / len(text) if text else 0.0,
        "function_word_ratio": func_count / len(words) if words else 0.0,
        "hapax_legomena_ratio": hapax / len(unique_words) if unique_words else 0.0,
        "avg_syllables_per_word": np.mean([max(1, sum(1 for c in w.lower() if c in "aeiou")) for w in words]),
    }


# ---------------------------------------------------------------------------
# Synthetic dataset
# ---------------------------------------------------------------------------

HUMAN_TEXTS = [
    "Hey! so i was thinking we should totally go to that new restaurant downtown lol. heard the pasta is amazing. lmk if ur free saturday?",
    "ok so basically the project is due next week and i haven't even started... classic me. gonna need to pull an all-nighter tbh",
    "Just got back from vacation and my inbox is a DISASTER. 847 unread emails. why. also my cat knocked over the plant while I was gone smh",
    "Had the weirdest dream last night that my teeth were falling out?? looked it up apparently it means stress. no kidding haha",
    "The meeting went way longer than expected. Bob kept going off on tangents about his golf game. Like dude, nobody cares about your handicap",
    "I can't believe they cancelled the show!! I was literally counting down the days. This is the worst news ever",
    "Tried making sourdough again. It turned out... ok I guess? Still not as good as the bakery but whatever",
    "My kid drew a picture of our family and gave me like 3 hairs on my head. I'm not THAT bald right?? RIGHT??",
    "Traffic was absolutely bonkers this morning. Took me 2 hours to drive what's usually a 30 min commute. I need to move closer to work",
    "Dear valued customer, I wanted to personally thank you for choosing our service. Your feedback on the dashboard was incredibly helpful. - Sarah, Product Lead",
]

AI_TEXTS = [
    "In the realm of cybersecurity, phishing attacks represent a significant and growing threat to organizations worldwide. These sophisticated social engineering techniques exploit human psychology to gain unauthorized access to sensitive information and systems.",
    "The implementation of machine learning algorithms in threat detection systems has demonstrated remarkable improvements in identifying previously unknown attack vectors. By leveraging neural network architectures, modern security platforms can analyze patterns across multiple data streams simultaneously.",
    "Effective password management remains a cornerstone of personal cybersecurity hygiene. Organizations should implement multi-factor authentication, regular password rotation policies, and employee training programs to mitigate the risk of credential-based attacks.",
    "The proliferation of Internet of Things devices has introduced numerous vulnerabilities into corporate networks. Each connected device represents a potential entry point for malicious actors seeking to compromise organizational infrastructure.",
    "Cloud computing has fundamentally transformed the cybersecurity landscape, necessitating new approaches to data protection and access control. Organizations must carefully evaluate their cloud security posture to ensure compliance with regulatory requirements.",
    "Artificial intelligence and machine learning technologies offer unprecedented capabilities for detecting and responding to cyber threats in real-time. These systems can process vast quantities of data to identify anomalous patterns indicative of malicious activity.",
    "The adoption of zero-trust security frameworks represents a paradigm shift in organizational cybersecurity strategy. This approach eliminates implicit trust and continuously validates every stage of digital interaction.",
    "Regular security assessments and penetration testing are essential components of a comprehensive cybersecurity program. These proactive measures help organizations identify and remediate vulnerabilities before they can be exploited.",
    "The increasing sophistication of ransomware attacks poses a significant challenge to organizations across all sectors. Implementing robust backup strategies and incident response plans is critical for minimizing the impact of such attacks.",
    "Data encryption serves as a fundamental safeguard for protecting sensitive information both in transit and at rest. Modern encryption algorithms provide mathematical guarantees of security when properly implemented.",
]


def generate_training_data(n_samples=500):
    """Generate synthetic training data by augmenting templates."""
    rng = np.random.default_rng(42)
    texts, labels = [], []

    # Human samples (varied, informal, inconsistent)
    for _ in range(n_samples):
        base = rng.choice(HUMAN_TEXTS)
        # Add natural variation
        if rng.random() > 0.5:
            base = base.lower()
        if rng.random() > 0.7:
            base += " " + rng.choice(["lol", "haha", "tbh", "ngl", "imo", "smh", "bruh"])
        texts.append(base)
        labels.append(0)  # Human

    # AI samples (formal, consistent, well-structured)
    for _ in range(n_samples):
        base = rng.choice(AI_TEXTS)
        # AI text stays consistent
        texts.append(base)
        labels.append(1)  # AI

    return texts, labels


def main():
    print("=" * 60)
    print("PhishGuard — AI Content Detector Training (SVM)")
    print("=" * 60)

    texts, labels = generate_training_data(800)
    print(f"[*] Generated {len(texts)} samples (800 human + 800 AI)")

    # Extract features
    print("[*] Extracting stylometric features...")
    feature_names = list(extract_stylometric_features("test").keys())
    X = np.array([[v for v in extract_stylometric_features(t).values()] for t in texts])
    y = np.array(labels)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"[*] Split: train={len(X_train)}, test={len(X_test)}")

    # Train SVM
    print("[*] Training SVM (RBF kernel)...")
    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("svm", SVC(kernel="rbf", C=1.0, probability=True, random_state=42)),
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
    print("\n" + classification_report(y_test, y_pred, target_names=["Human", "AI-Generated"]))

    # Save
    models_dir = os.path.join(os.path.dirname(__file__), "..", "models")
    os.makedirs(models_dir, exist_ok=True)
    model_path = os.path.join(models_dir, "ai_detector_svm_v1.pkl")
    joblib.dump({"pipeline": pipeline, "feature_names": feature_names}, model_path)
    print(f"[✓] Model saved to {model_path}")

    # Sanity check
    print("\n[*] Sanity Check:")
    test_texts = [
        "hey!! u wont believe what happened at work today lmao. my boss literally forgot the meeting existed",
        "The implementation of advanced cybersecurity measures requires a comprehensive understanding of threat landscapes and risk management frameworks.",
    ]
    for text in test_texts:
        feats = np.array([[v for v in extract_stylometric_features(text).values()]])
        prob = pipeline.predict_proba(feats)[0][1]
        label = "AI-Generated" if prob >= 0.75 else "Uncertain" if prob >= 0.4 else "Human"
        print(f"  [{label} {prob*100:.0f}%] {text[:70]}...")

    print("\n✅ Training complete!")


if __name__ == "__main__":
    main()
