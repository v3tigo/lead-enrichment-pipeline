"""Pydantic schemas for inbound leads and enriched ICP outreach records."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class RawLead(BaseModel):
    company: str
    domain: str
    contact_name: str = ""
    contact_email: str = ""
    notes: str = ""


class EnrichedLeadAI(BaseModel):
    industry: str
    icp_fit_score: int = Field(..., ge=0, le=100)
    tier: Literal["tier_1_hot", "tier_2_warm", "tier_3_nurture"]
    pain_points: list[str] = Field(default_factory=list)
    value_proposition: str
    personalized_subject: str
    personalized_email: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class EnrichedLeadRecord(BaseModel):
    company: str
    domain: str
    contact_name: str
    contact_email: str
    website_status: str
    industry: str
    icp_fit_score: int
    tier: str
    pain_points: list[str]
    value_proposition: str
    personalized_subject: str
    personalized_email: str
    confidence: float
    mode: Literal["live", "dry_run"]
