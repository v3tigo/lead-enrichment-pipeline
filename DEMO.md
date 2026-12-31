# Demo — AI Lead Enrichment & Outreach Drafting Pipeline

Back to the [README](README.md) for problem, stack and limitations.

**Status:** working prototype. Drafts only — it sends nothing. Every draft
needs a human to check facts and tone before use. Sample leads are fake
(`.example` domains); scraping touches public homepages only.

## Run it in 60 seconds

```bash
git clone https://github.com/v3tigo/lead-enrichment-pipeline
cd lead-enrichment-pipeline
pip install -e ".[dev]"
pytest -v
lead-enrich --input samples/leads.csv --dry-run
```

Dry-run mode needs no API key and makes no live requests against the sample
domains, so it is safe to run as-is.

## Sample input (`samples/leads.csv`)

```csv
company,domain,contact_name,contact_email,notes
SwiftShip Logistics,example.com,Amara Okafor,amara@swiftship.example,15-person freight broker copying tracking emails into spreadsheets
Northstar Dental Group,example.org,David Kim,dkim@northstardental.example,3 clinics needing automated patient intake and appointment reminders
```

## Expected output

An enriched CSV + JSON export with, per lead:

- **ICP score (0–100)** — a rough fit guide, not a validated sales predictor.
- **Likely pain points** — inferred from the notes/homepage, e.g. manual
  tracking-email copying for SwiftShip; intake/reminder admin for Northstar.
- **Personalised outreach draft** — referencing that pain point, ready for
  human review. Nothing is sent.

> Described from the pipeline's documented behaviour on the committed sample;
> exact scores/wording vary with the LLM used in live mode. The README's
> placeholder demo/testing sections are tracked in the open roadmap issues.

## What to look at

1. **Score + pain points side by side** — the score is only useful if the
   reasoning is inspectable; check the export fields, not just the number.
2. **Draft quality gate** — drafts are starting points for a human, and the
   pipeline is explicit about that.
3. **Failure honesty** — JS-rendered or scraper-blocking homepages return
   little; see Limitations in the README and the open issues on robots/ToS
   checks and insufficient-data handling.
