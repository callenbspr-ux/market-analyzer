from __future__ import annotations

from pydantic import BaseModel, Field


class CampaignCreate(BaseModel):
    name: str = Field(..., description="Campaign name")
    product_name: str = Field(..., description="Product being marketed")
    company_name: str = Field(..., description="Company running the campaign")
    product_category: str = Field(default="", description="Product category/industry")
    campaign_type: str = Field(default="social_media", description="Type: social_media, product_launch, rebrand, promotion")
    campaign_description: str = Field(default="", description="Detailed campaign description")
    target_audience: str = Field(default="", description="Target audience description")
    key_messages: list[str] = Field(default_factory=list, description="Key campaign messages")
    channels: list[str] = Field(default_factory=lambda: ["Twitter", "Reddit"])
    budget_tier: str = Field(default="medium", description="Budget: low, medium, high")
    audience_type: str = Field(default="general", description="Persona set: general, consumer, b2b, social_media, premium, budget")
    market_context: str = Field(default="", description="Optional market context")
    max_rounds: int = Field(default=10, ge=2, le=30)


class CampaignResponse(BaseModel):
    id: str
    name: str
    product_name: str
    company_name: str
    campaign_type: str
    status: str
    progress: int
    error_message: str | None = None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class CampaignDetail(CampaignResponse):
    product_category: str
    campaign_description: str
    target_audience: str
    key_messages: list[str]
    channels: list[str]
    budget_tier: str
    audience_type: str
    market_context: str
    mirofish_project_id: str | None = None
    mirofish_simulation_id: str | None = None
    mirofish_report_id: str | None = None
    results: dict | None = None

    model_config = {"from_attributes": True}
