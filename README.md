# Terms Requirement Extractor

Small API/CLI app that fetches a terms page (including CloudWorks terms) and
extracts relevant snippets by topic keywords.

## Setup

1. Install dependencies:
   - `python -m pip install -r requirements.txt`
2. Run API:
   - `uvicorn app.main:app --reload --port 8000`
3. Run tests:
   - `pytest -q`

## API usage

`POST /extract`

Example request:

{
  "url": "https://crowdworks.jp/pages/terms",
  "requirements": [
    {"name": "fees", "keywords": ["fee", "commission", "payment", "手数料"]},
    {"name": "termination", "keywords": ["termination", "cancel", "解除"]}
  ],
  "top_k": 3,
  "allow_insecure_ssl": false
}

If `requirements` is omitted, built-in defaults are used:
- fees
- prohibited_actions
- termination
- ip_and_rights
- dispute_and_jurisdiction

## CLI usage

Default topics:
- `python -m app.cli "https://crowdworks.jp/pages/terms"`

Custom topic:
- `python -m app.cli "https://crowdworks.jp/pages/terms" --requirement "fees:手数料,報酬,payment"`

When SSL certificate validation fails in restricted environments:
- API: set `"allow_insecure_ssl": true` in request body (testing only)
- CLI: add `--insecure` (testing only)

## Notes

- This tool performs keyword-based extraction, not legal advice.
- Review extracted snippets before decision-making.
