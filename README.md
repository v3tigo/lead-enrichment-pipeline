# AI Lead Enrichment & Personalized Outreach Pipeline

Batch-enriches raw lead CSVs by scraping public company homepages, scoring ICP fit (0–100), identifying pain points, and generating personalized outreach drafts—exporting clean CSV + JSON artifacts via GitHub Actions.

```bash
pip install -e ".[dev]"
pytest -v
lead-enrich --input samples/leads.csv --dry-run
```


---

## Demo (Dry-Run Output)

**Command:**
```bash
PYTHONPATH=src python3 -m lead_enrich.cli --input samples/leads.csv --dry-run --no-web
```

**Captured Output (`output/enriched_leads.json` snippet):**
```json
[
  {
    "company": "SwiftShip Logistics",
    "domain": "example.com",
    "contact_name": "Amara Okafor",
    "website_status": "skipped_dry_run",
    "industry": "B2B Operations / Services",
    "icp_fit_score": 86,
    "tier": "tier_1_hot",
    "pain_points": ["manual data entry", "slow client reporting"],
    "personalized_subject": "Quick idea for SwiftShip Logistics's ops workflow",
    "confidence": 0.89,
    "mode": "dry_run"
  }
]
```

## Test Results

**Command:** `PYTHONPATH=src pytest tests -v`
```text
tests/test_lead_enrich.py::test_html_to_text_strips_scripts PASSED [ 50%]
tests/test_lead_enrich.py::test_dry_run_enrichment_pipeline PASSED [100%]
2 passed in 0.30s
```

## Limitations
- **Static HTML Scraper:** Live scraping uses `requests` + HTML stripping; JavaScript-rendered SPAs or sites behind Cloudflare/bot protection will return limited text.
- **No Automated Email Sending / CRM Sync:** Outputs enriched CSV and JSON artifacts for review; HubSpot/Salesforce/Gmail sending is intentionally decoupled to prevent accidental spam.
- **Dry-Run Scoring:** `--dry-run` returns deterministic ICP scores for CI verification without calling an external LLM.
