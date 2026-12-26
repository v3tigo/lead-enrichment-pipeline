"""CLI for batch lead enrichment from CSV to enriched CSV + JSON."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from lead_enrich.enricher import LeadEnricher
from lead_enrich.schemas import EnrichedLeadRecord, RawLead


def load_leads_csv(path: Path) -> list[RawLead]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return [RawLead.model_validate(row) for row in csv.DictReader(f)]


def write_enriched_csv(records: list[EnrichedLeadRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(EnrichedLeadRecord.model_fields.keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for rec in records:
            row = rec.model_dump()
            row["pain_points"] = "; ".join(rec.pain_points)
            writer.writerow(row)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Enrich leads CSV with AI ICP scoring.")
    parser.add_argument("--input", default="samples/leads.csv")
    parser.add_argument("--output-csv", default="output/enriched_leads.csv")
    parser.add_argument("--output-json", default="output/enriched_leads.json")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-web", action="store_true", help="Skip live HTTP website fetch.")
    args = parser.parse_args(argv)

    leads = load_leads_csv(Path(args.input))
    enricher = LeadEnricher.from_env(force_dry_run=args.dry_run, fetch_web=not args.no_web)
    records = [enricher.enrich(lead) for lead in leads]

    write_enriched_csv(records, Path(args.output_csv))
    json_path = Path(args.output_json)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(
        json.dumps([r.model_dump() for r in records], indent=2),
        encoding="utf-8",
    )
    print(f"Enriched {len(records)} leads -> {args.output_csv} & {args.output_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
