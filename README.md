# HR Document Classifier and Summarizer

An AI-powered pipeline that uses the Claude API to automatically classify, summarize, and extract structured data from HR documents — turning unstructured text into a clean, queryable CSV that HR teams can act on.

## Problem

HR teams handle high volumes of repetitive documents — job descriptions, policy FAQs, onboarding emails, offer letters, performance reviews. Reading, sorting, and summarizing these manually is time-consuming and error-prone. This tool automates that layer.

## Solution

Drop any `.txt` HR documents into the `sample_docs/` folder. Run the pipeline. Get a structured CSV with:

- **Document type** (job description, policy FAQ, onboarding email, offer letter, performance review)
- **Plain-language summary** (1-2 sentences)
- **Extracted key fields** (role, department, effective date, deadlines, salary, etc.)
- **Action required** flag (does a human need to do something?)
- **Confidence score** (high / medium / low)

## Example Output

| filename | doc_type | summary | key_fields | action_required | confidence |
|---|---|---|---|---|---|
| offer_letter_morgan_chen.txt | offer_letter | Offer letter for Morgan Chen joining as ML Engineer at $155k starting Aug 4 2026 | role: ML Engineer; salary: $155,000; start_date: Aug 4 2026; deadline: Jul 5 2026 | True | high |
| policy_faq_remote_work.txt | policy_faq | Remote work FAQ covering eligibility, request process, equipment, and international work | effective_date: Jan 1 2026; author: People Operations; contact: hr@company.com | False | high |
| performance_review_jamie_rivera.txt | performance_review | Mid-year review for Jamie Rivera rated Meets Expectations with a 3% merit raise recommended | employee: Jamie Rivera; rating: 3/5; salary_increase: 3%; deadline: 10 business days | True | high |

## Project Structure

```
hr-doc-automation/
├── classifier.py          # Main pipeline — calls Claude API, outputs CSV
├── requirements.txt       # Python dependencies
├── sample_docs/           # Drop .txt HR documents here
│   ├── job_description_data_engineer.txt
│   ├── policy_faq_remote_work.txt
│   ├── onboarding_email_alex_johnson.txt
│   ├── offer_letter_morgan_chen.txt
│   └── performance_review_jamie_rivera.txt
└── output/
    └── results.csv        # Generated at runtime — not committed to repo
```

## How It Works

1. Reads all `.txt` files from `sample_docs/`
2. Sends each document to Claude (`claude-sonnet-4-6`) with a structured system prompt
3. Parses the JSON response and extracts classification + key fields
4. Writes all results to `output/results.csv`

The system prompt instructs Claude to return a consistent JSON schema — no free-form text — which makes the output reliable and parseable. Error handling covers malformed JSON and API failures gracefully.

## Setup and Usage

**1. Clone the repo**
```bash
git clone https://github.com/HarshaPrakash1/hr-doc-automation.git
cd hr-doc-automation
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Set your API key**
```bash
export ANTHROPIC_API_KEY=your_api_key_here
```
Get a key at [console.anthropic.com](https://console.anthropic.com)

**4. Add your documents**

Drop any `.txt` files into `sample_docs/`. The pipeline handles all document types automatically.

**5. Run the pipeline**
```bash
python classifier.py
```

Results appear in `output/results.csv`.

## Design Decisions

- **Synthetic/de-identified data only** — no real employee PII in the development loop. All sample documents use fictional names and data.
- **JSON-only Claude output** — the system prompt enforces strict JSON schema, avoiding the need to parse free-form text.
- **Graceful error handling** — if Claude returns malformed JSON or the API fails, the row is written with `doc_type: error` rather than crashing the pipeline.
- **Minimal dependencies** — only `anthropic` required. No heavy ML frameworks.

## Extending This

- **Add more document types** — edit the `doc_type` enum in the system prompt
- **Extract additional fields** — update the `key_fields` instruction in `SYSTEM_PROMPT`
- **Batch processing** — the pipeline already handles any number of files in `sample_docs/`
- **Slack/email alerts** — add a notification step after CSV generation for action-required documents
- **Web UI** — wrap `classifier.py` in a Flask or Streamlit app for a browser-based interface

## Tech Stack

- Python 3.9+
- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)
- Claude Sonnet (`claude-sonnet-4-6`)

## Author

Harsha Prakash | [linkedin.com/in/harshaprakash1](https://linkedin.com/in/harshaprakash1) | [github.com/HarshaPrakash1](https://github.com/HarshaPrakash1)