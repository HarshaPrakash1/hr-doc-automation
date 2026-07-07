"""
HR Document Classifier and Summarizer
Uses the Claude API to classify and extract structured data from HR documents.
"""

import os
import json
import csv
import anthropic
from pathlib import Path


# ── Config ──────────────────────────────────────────────────────────────────
DOCS_DIR = Path("sample_docs")
OUTPUT_FILE = Path("output/results.csv")
MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 800

SYSTEM_PROMPT = """You are an HR document analyst. 
Given the text of an HR document, return ONLY a valid JSON object with no extra text.
The JSON must have exactly these fields:
- doc_type: one of [job_description, policy_faq, onboarding_email, performance_review, offer_letter, other]
- summary: a 1-2 sentence plain-language summary of the document
- key_fields: a flat dict of the most important extracted fields (e.g. role, department, effective_date, author)
- action_required: true or false — whether this document requires a human to take action
- confidence: high, medium, or low — your confidence in the classification"""

# ── Core function ────────────────────────────────────────────────────────────

def classify_document(client: anthropic.Anthropic, text: str, filename: str) -> dict:
    """Send a document to Claude and return structured classification."""
    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": f"Classify this HR document:\n\n{text}"
                }
            ]
        )
        raw = response.content[0].text.strip()

        # Strip markdown fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        result = json.loads(raw)
        result["filename"] = filename
        return result

    except json.JSONDecodeError as e:
        print(f"  [!] JSON parse error for {filename}: {e}")
        return {
            "filename": filename,
            "doc_type": "error",
            "summary": "Failed to parse Claude response",
            "key_fields": {},
            "action_required": False,
            "confidence": "low"
        }
    except Exception as e:
        print(f"  [!] Error processing {filename}: {e}")
        return {
            "filename": filename,
            "doc_type": "error",
            "summary": str(e),
            "key_fields": {},
            "action_required": False,
            "confidence": "low"
        }


def flatten_key_fields(key_fields: dict) -> str:
    """Convert nested key_fields dict to a readable string for CSV."""
    if not isinstance(key_fields, dict):
        return str(key_fields)
    return "; ".join(f"{k}: {v}" for k, v in key_fields.items())


# ── Main pipeline ─────────────────────────────────────────────────────────────

def run_pipeline():
    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise EnvironmentError(
            "ANTHROPIC_API_KEY not set. "
            "Run: export ANTHROPIC_API_KEY=your_key_here"
        )

    client = anthropic.Anthropic()
    OUTPUT_FILE.parent.mkdir(exist_ok=True)

    # Collect all .txt files
    docs = list(DOCS_DIR.glob("*.txt"))
    if not docs:
        print(f"No .txt files found in {DOCS_DIR}/")
        return

    print(f"Found {len(docs)} document(s). Processing...\n")

    results = []
    for doc_path in sorted(docs):
        print(f"  Processing: {doc_path.name}")
        text = doc_path.read_text(encoding="utf-8")
        result = classify_document(client, text, doc_path.name)
        results.append(result)
        print(f"    Type: {result.get('doc_type')} | Confidence: {result.get('confidence')}")

    # Write CSV
    fieldnames = [
        "filename", "doc_type", "summary",
        "key_fields", "action_required", "confidence"
    ]

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow({
                "filename": r.get("filename", ""),
                "doc_type": r.get("doc_type", ""),
                "summary": r.get("summary", ""),
                "key_fields": flatten_key_fields(r.get("key_fields", {})),
                "action_required": r.get("action_required", ""),
                "confidence": r.get("confidence", "")
            })

    print(f"\nDone. Results saved to {OUTPUT_FILE}")
    print("\n--- Preview ---")
    for r in results:
        print(f"  {r['filename']:<35} {r['doc_type']:<20} {r['confidence']}")


if __name__ == "__main__":
    run_pipeline()