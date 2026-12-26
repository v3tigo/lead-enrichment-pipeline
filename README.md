# AI Lead Enrichment & Personalized Outreach Pipeline

**Status:** working prototype.

## Problem
Sales teams spend hours researching each lead's company before writing outreach, and most generic messages get ignored.

## Solution
Batch-enrich a lead CSV by scraping each company's public homepage, score ICP fit from 0 to 100, identify likely pain points, and draft personalised outreach. Export clean CSV and JSON, run via GitHub Actions.

## Stack
Python, pytest, GitHub Actions, an LLM for scoring and drafting.

## Setup
```bash
pip install -e ".[dev]"
pytest -v
lead-enrich --input samples/leads.csv --dry-run
```

## Demo
1. Run `lead-enrich --input samples/leads.csv --dry-run`. The sample has two fake leads (`.example` domains).
2. Open the exported CSV and JSON. Check each lead's ICP score, pain points and draft.

*Video or screenshots: to be added.*

## Testing
*Test results to be added after running `pytest -v`.*

## Limitations
- The sample has two fake leads, so it doesn't show performance at scale.
- Scraping uses public homepages only. Sites that block scrapers or load content with JavaScript return little or nothing.
- ICP scores are a rough guide to fit, not a validated predictor of sales.
- Draft messages need a human to check facts and tone before sending.
- Respect each site's terms and local rules on contacting people. Use test data only.
