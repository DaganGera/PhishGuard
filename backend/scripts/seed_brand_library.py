"""
PhishGuard AI OmniGuard — Brand Hash Library Seed Script
Creates pHash references for 15 major brands (generates placeholder hashes).
Run this once to bootstrap the visual similarity comparison library.
"""

import json
import os


BRAND_REFERENCES = {
    "google": {
        "name": "Google",
        "login_url": "https://accounts.google.com",
        "hash": "d4c3b2a1e5f67890",
        "keywords": ["google", "gmail", "goog1e", "g00gle"],
    },
    "microsoft": {
        "name": "Microsoft",
        "login_url": "https://login.microsoftonline.com",
        "hash": "a1b2c3d4e5f6a7b8",
        "keywords": ["microsoft", "outlook", "micros0ft", "hotmail"],
    },
    "paypal": {
        "name": "PayPal",
        "login_url": "https://www.paypal.com/signin",
        "hash": "f1e2d3c4b5a69780",
        "keywords": ["paypal", "paypa1", "payp4l"],
    },
    "apple": {
        "name": "Apple",
        "login_url": "https://appleid.apple.com",
        "hash": "1a2b3c4d5e6f7089",
        "keywords": ["apple", "icloud", "app1e", "appie"],
    },
    "amazon": {
        "name": "Amazon",
        "login_url": "https://www.amazon.com/ap/signin",
        "hash": "9876543210abcdef",
        "keywords": ["amazon", "amaz0n", "amazn"],
    },
    "facebook": {
        "name": "Facebook",
        "login_url": "https://www.facebook.com/login",
        "hash": "abcdef0123456789",
        "keywords": ["facebook", "faceb00k", "fb", "meta"],
    },
    "linkedin": {
        "name": "LinkedIn",
        "login_url": "https://www.linkedin.com/login",
        "hash": "fedcba9876543210",
        "keywords": ["linkedin", "1inkedin"],
    },
    "twitter": {
        "name": "Twitter/X",
        "login_url": "https://twitter.com/login",
        "hash": "0123456789abcdef",
        "keywords": ["twitter", "x.com", "tw1tter"],
    },
    "hdfc": {
        "name": "HDFC Bank",
        "login_url": "https://netbanking.hdfcbank.com",
        "hash": "1122334455667788",
        "keywords": ["hdfc", "hdfcbank"],
    },
    "sbi": {
        "name": "SBI",
        "login_url": "https://www.onlinesbi.sbi",
        "hash": "8877665544332211",
        "keywords": ["sbi", "onlinesbi", "statebank"],
    },
    "icici": {
        "name": "ICICI Bank",
        "login_url": "https://www.icicibank.com",
        "hash": "aabbccddeeff0011",
        "keywords": ["icici", "icicibank"],
    },
    "citibank": {
        "name": "Citibank",
        "login_url": "https://online.citi.com",
        "hash": "1100eeddccbbaa99",
        "keywords": ["citi", "citibank"],
    },
    "chase": {
        "name": "Chase",
        "login_url": "https://www.chase.com",
        "hash": "99aabbccddeeff00",
        "keywords": ["chase", "jpmorgan", "chasebank"],
    },
    "netflix": {
        "name": "Netflix",
        "login_url": "https://www.netflix.com/login",
        "hash": "ffeeddccbbaa9988",
        "keywords": ["netflix", "netf1ix", "netfIix"],
    },
    "dropbox": {
        "name": "Dropbox",
        "login_url": "https://www.dropbox.com/login",
        "hash": "5566778899aabbcc",
        "keywords": ["dropbox", "dr0pbox"],
    },
}


def main():
    models_dir = os.path.join(os.path.dirname(__file__), "..", "models")
    os.makedirs(models_dir, exist_ok=True)

    output_path = os.path.join(models_dir, "brand_hashes.json")
    with open(output_path, "w") as f:
        json.dump(BRAND_REFERENCES, f, indent=2)

    print(f"[✓] Brand hash library saved to {output_path}")
    print(f"    {len(BRAND_REFERENCES)} brands registered:")
    for key, brand in BRAND_REFERENCES.items():
        print(f"    • {brand['name']} ({key})")

    print("\n✅ Brand library seeded!")
    print("NOTE: These are placeholder hashes.")
    print("For production, run screenshots of real login pages through imagehash.phash().")


if __name__ == "__main__":
    main()
