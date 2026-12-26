from __future__ import annotations

from pathlib import Path

from lead_enrich.cli import load_leads_csv, write_enriched_csv
from lead_enrich.enricher import LeadEnricher
from lead_enrich.scraper import html_to_text


def test_html_to_text_strips_scripts() -> None:
    html = (
        "<html><script>alert(1)</script><body><h1>Acme Ops</h1>"
        "<p>Automate fast.</p></body></html>"
    )
    text = html_to_text(html)
    assert "alert" not in text
    assert "Acme Ops" in text


def test_dry_run_enrichment_pipeline(tmp_path: Path) -> None:
    leads = load_leads_csv(Path(__file__).resolve().parents[1] / "samples" / "leads.csv")
    enricher = LeadEnricher(dry_run=True)
    records = [enricher.enrich(lead) for lead in leads]
    assert len(records) == 2
    assert records[0].tier == "tier_1_hot"

    out_csv = tmp_path / "out.csv"
    write_enriched_csv(records, out_csv)
    assert out_csv.exists()
    assert "SwiftShip Logistics" in out_csv.read_text(encoding="utf-8")
