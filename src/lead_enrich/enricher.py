"""LLM-powered ICP scoring and personalized outreach generator."""

from __future__ import annotations

import json
import os
import time
from typing import Any

import requests
from pydantic import ValidationError

from lead_enrich.schemas import EnrichedLeadAI, EnrichedLeadRecord, RawLead
from lead_enrich.scraper import fetch_company_context

SYSTEM_PROMPT = """You are a senior B2B revenue operations strategist.
Given a lead's company info, notes, and website snippet, return ONLY valid JSON:
- "industry": string
- "icp_fit_score": integer 0-100 (higher = better fit for AI workflow automation)
- "tier": "tier_1_hot" (score>=80), "tier_2_warm" (50-79), or "tier_3_nurture" (<50)
- "pain_points": array of 1-3 short strings
- "value_proposition": concise 1-sentence automation pitch tailored to them
- "personalized_subject": short email subject line (<60 chars)
- "personalized_email": concise 3-4 sentence outreach email mentioning their specific context
- "confidence": float 0.0-1.0
"""


def _extract_json(raw: str) -> dict[str, Any]:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    return json.loads(cleaned)


class LeadEnricher:
    def __init__(
        self,
        api_key: str = "",
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4o-mini",
        dry_run: bool = False,
        fetch_web: bool = True,
    ) -> None:
        self.api_key = api_key.strip()
        self.base_url = base_url.strip().rstrip("/")
        self.model = model.strip()
        self.dry_run = dry_run or not bool(self.api_key)
        self.fetch_web = fetch_web
        self.session = requests.Session()

    @classmethod
    def from_env(cls, force_dry_run: bool = False, fetch_web: bool = True) -> LeadEnricher:
        return cls(
            api_key=os.getenv("LLM_API_KEY", ""),
            base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"),
            model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            dry_run=force_dry_run,
            fetch_web=fetch_web,
        )

    def enrich(self, lead: RawLead) -> EnrichedLeadRecord:
        if self.fetch_web and not self.dry_run:
            web_status, web_text = fetch_company_context(lead.domain)
        else:
            web_status = "skipped_dry_run" if self.dry_run else "disabled"
            web_text = lead.notes or f"Company domain: {lead.domain}"

        if self.dry_run:
            ai_data = EnrichedLeadAI(
                industry="B2B Operations / Services",
                icp_fit_score=86,
                tier="tier_1_hot",
                pain_points=["manual data entry", "slow client reporting"],
                value_proposition=(
                    f"Automate {lead.company}'s repetitive intake and reporting workflows."
                ),
                personalized_subject=f"Quick idea for {lead.company}'s ops workflow",
                personalized_email=(
                    f"Hi {lead.contact_name or 'there'},\n\n"
                    f"I noticed {lead.company} is scaling operations and likely spending hours "
                    "on manual data syncs. We build lightweight AI + GitHub Actions workflows "
                    "that cut manual ops time by 10+ hours/week. Open to a 10-min chat?"
                ),
                confidence=0.89,
            )
            mode = "dry_run"
        else:
            ai_data = self._call_llm_with_retry(lead, web_text)
            mode = "live"

        return EnrichedLeadRecord(
            company=lead.company,
            domain=lead.domain,
            contact_name=lead.contact_name,
            contact_email=lead.contact_email,
            website_status=web_status,
            industry=ai_data.industry,
            icp_fit_score=ai_data.icp_fit_score,
            tier=ai_data.tier,
            pain_points=ai_data.pain_points,
            value_proposition=ai_data.value_proposition,
            personalized_subject=ai_data.personalized_subject,
            personalized_email=ai_data.personalized_email,
            confidence=ai_data.confidence,
            mode=mode,
        )

    def _call_llm_with_retry(self, lead: RawLead, web_text: str) -> EnrichedLeadAI:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Company: {lead.company}\nDomain: {lead.domain}\n"
                    f"Contact: {lead.contact_name}\nNotes: {lead.notes}\n\n"
                    f"Website snippet:\n{web_text}"
                ),
            },
        ]
        last_err: Exception | None = None
        for attempt in range(1, 4):
            try:
                resp = self.session.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "response_format": {"type": "json_object"},
                        "temperature": 0.2,
                        "messages": messages,
                    },
                    timeout=30,
                )
                resp.raise_for_status()
                content = resp.json()["choices"][0]["message"]["content"]
                return EnrichedLeadAI.model_validate(_extract_json(content))
            except (json.JSONDecodeError, ValidationError, requests.RequestException) as err:
                last_err = err
                if attempt < 3:
                    time.sleep(attempt)
        raise RuntimeError(f"Lead enrichment failed: {last_err}")
