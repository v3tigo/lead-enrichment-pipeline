"""Zero-dependency B2B lead scorer and personalized outreach generator."""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

PAIN_SIGNALS = {
    "manual": ("manual data entry", 20),
    "spreadsheet": ("spreadsheet copy-paste", 20),
    "intake": ("patient/client intake bottlenecks", 18),
    "reporting": ("slow manual reporting", 15),
    "invoice": ("invoice reconciliation overhead", 15),
    "crm": ("disconnected CRM workflows", 12),
    "scaling": ("scaling operations", 10),
    "clinic": ("clinical admin overhead", 15),
    "broker": ("high-volume coordination", 12),
}


def strip_html(raw_html: str, max_chars: int = 1200) -> str:
    cleaned = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", raw_html)
    cleaned = re.sub(r"(?s)<[^>]+>", " ", cleaned)
    cleaned = html.unescape(cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_chars]


def fetch_homepage_snippet(domain: str, timeout: int = 6) -> tuple[str, str]:
    clean_domain = re.sub(r"[^a-zA-Z0-9.-]", "", domain.strip())
    if not clean_domain or clean_domain.endswith((".example", ".local", ".test")):
        return "skipped_placeholder_domain", ""

    url = f"https://{clean_domain}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "LeadEnrichmentSkill/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(150_000).decode("utf-8", errors="replace")
            return "fetched_ok", strip_html(raw)
    except (urllib.error.URLError, TimeoutError, ValueError):
        return "fetch_failed", ""


def score_and_draft(row: Dict[str, str], fetch_web: bool = False) -> Dict[str, Any]:
    company = (row.get("company") or "").strip()
    domain = (row.get("domain") or "").strip()
    contact_name = (row.get("contact_name") or "").strip()
    contact_email = (row.get("contact_email") or "").strip()
    notes = (row.get("notes") or "").strip()

    web_status = "skipped"
    web_snippet = ""
    if fetch_web and domain:
        web_status, web_snippet = fetch_homepage_snippet(domain)

    combined = f"{company} {notes} {web_snippet}".lower()
    matched_pains: List[str] = []
    score = 45  # Base B2B fit score

    for keyword, (label, weight) in PAIN_SIGNALS.items():
        if keyword in combined:
            matched_pains.append(label)
            score += weight

    if contact_email:
        score += 10
    score = min(100, score)

    if score >= 80:
        tier = "tier_1_hot"
    elif score >= 50:
        tier = "tier_2_warm"
    else:
        tier = "tier_3_nurture"

    top_pain = matched_pains[0] if matched_pains else "repetitive operational workflows"
    subject = f"Quick idea for {company}'s ops workflow"[:58]
    greeting = contact_name or "there"
    email_body = (
        f"Hi {greeting},\n\n"
        f"I noticed {company} is handling {top_pain}. "
        "We build lightweight AI and workflow automations that cut manual admin by 10+ hours/week "
        "without replacing your existing tools. Open to a quick 10-minute chat this week?"
    )

    return {
        "company": company,
        "domain": domain,
        "contact_name": contact_name,
        "contact_email": contact_email,
        "website_status": web_status,
        "icp_fit_score": score,
        "tier": tier,
        "pain_points": matched_pains[:3] or ["manual operational workflows"],
        "personalized_subject": subject,
        "personalized_email": email_body,
        "requires_human_approval": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Score B2B leads and draft outreach.")
    parser.add_argument("--input", required=True, help="Path to input leads CSV")
    parser.add_argument("--output-dir", default="output", help="Directory for CSV/JSON outputs")
    parser.add_argument("--fetch-web", action="store_true", help="Fetch public homepage text")
    args = parser.parse_args()

    in_path = Path(args.input)
    with in_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    enriched = [score_and_draft(r, fetch_web=args.fetch_web) for r in rows]
    enriched.sort(key=lambda x: x["icp_fit_score"], reverse=True)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "enriched_leads.json"
    json_path.write_text(json.dumps(enriched, indent=2), encoding="utf-8")

    csv_path = out_dir / "enriched_leads.csv"
    fieldnames = [
        "company",
        "domain",
        "contact_name",
        "contact_email",
        "website_status",
        "icp_fit_score",
        "tier",
        "pain_points",
        "personalized_subject",
        "personalized_email",
        "requires_human_approval",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for item in enriched:
            row_copy = dict(item)
            row_copy["pain_points"] = "; ".join(item["pain_points"])
            writer.writerow(row_copy)

    print(f"Processed {len(enriched)} leads -> {csv_path} & {json_path}")


if __name__ == "__main__":
    main()
