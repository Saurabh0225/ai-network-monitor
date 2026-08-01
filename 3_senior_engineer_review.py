#!/usr/bin/env python3
"""
3_senior_engineer_review.py -- AI-augmented senior engineer review
Reads anomaly_summary.csv and sends it to Groq's LLaMA 3.3 70B model
to get a practical, data-driven network health review.
"""

import os
import sys

SUMMARY_CSV = "anomaly_summary.csv"
OUTPUT_FILE = "senior_engineer_review.txt"
MODEL = "llama-3.3-70b-versatile"


def _base_dir() -> str:
    return os.path.dirname(os.path.abspath(__file__))


def load_summary(path: str) -> str:
    """Read anomaly_summary.csv as plain text for the LLM prompt."""
    if not os.path.isfile(path):
        print(f"[ERROR] '{path}' not found. Run 2_analyze_anomalies.py first.")
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        content = f.read().strip()

    if not content:
        print("[ERROR] anomaly_summary.csv is empty -- nothing to review.")
        sys.exit(1)

    return content


def get_review(summary_text: str) -> str:
    """Call Groq API and return the senior engineer review."""
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        print(
            "[ERROR] GROQ_API_KEY environment variable is not set.\n"
            "  1. Get a free API key at https://console.groq.com\n"
            "  2. Set it:\n"
            "       Windows PowerShell:  $env:GROQ_API_KEY = 'your-key'\n"
            "       Linux / macOS:       export GROQ_API_KEY='your-key'\n"
        )
        sys.exit(1)

    try:
        from groq import Groq
    except ImportError:
        print("[ERROR] 'groq' package not installed. Run: pip install groq")
        sys.exit(1)

    client = Groq(api_key=api_key)

    system_prompt = (
        "You are a senior network engineer giving a junior engineer a direct, "
        "practical 1:1 review of their network health monitoring data. "
        "Reference actual numbers from the data provided. "
        "Flag any real risks you see. "
        "Give 2-3 prioritized action items. "
        "End with one line of encouragement. "
        "Keep the entire response under 200 words."
    )

    user_prompt = (
        "Here is the network health anomaly summary from our monitoring run:\n\n"
        f"{summary_text}\n\n"
        "Please review this data and give me your assessment."
    )

    print("[INFO] Sending data to Groq API (LLaMA 3.3 70B)...")

    try:
        chat = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=400,
        )
    except Exception as exc:
        print(f"[ERROR] Groq API call failed: {exc}")
        sys.exit(1)

    return chat.choices[0].message.content.strip()


def main() -> None:
    base = _base_dir()
    summary_path = os.path.join(base, SUMMARY_CSV)
    output_path = os.path.join(base, OUTPUT_FILE)

    print("=" * 60)
    print("  Senior Engineer Review (AI-Powered)")
    print("=" * 60)

    summary_text = load_summary(summary_path)
    print(f"\n[INFO] Loaded summary from {SUMMARY_CSV}")

    review = get_review(summary_text)

    # Save to file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(review + "\n")
    print(f"\n[SAVED] Review -> {output_path}\n")

    # Print to console
    print("-" * 60)
    print(review)
    print("-" * 60)
    print("\n[DONE] Senior engineer review complete.")


if __name__ == "__main__":
    main()
