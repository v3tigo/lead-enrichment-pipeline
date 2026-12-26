# AI Lead Enrichment & Personalized Outreach Pipeline

Batch-enriches raw lead CSVs by scraping public company homepages, scoring ICP fit (0–100), identifying pain points, and generating personalized outreach drafts—exporting clean CSV + JSON artifacts via GitHub Actions.

```bash
pip install -e ".[dev]"
pytest -v
lead-enrich --input samples/leads.csv --dry-run
```
