from __future__ import annotations

from pydantic import BaseModel, Field


class SentimentCreate(BaseModel):
    name: str = Field(..., description="Analysis name")
    brand_name: str = Field(..., description="Brand/product to analyze")
    product_description: str = Field(default="", description="Description of the brand/product")
    recent_news: list[str] = Field(default_factory=list, description="Recent news events about the brand")
    target_demographics: str = Field(default="", description="Target demographics to simulate")
    industry: str = Field(default="", description="Industry context")
    audience_type: str = Field(default="general")
    max_rounds: int = Field(default=10, ge=2, le=30)


class SentimentResponse(BaseModel):
    id: str
    name: str
    brand_name: str
    status: str
    progress: int
    error_message: str | None = None
    created_at: str

    model_config = {"from_attributes": True}


class SentimentDetail(SentimentResponse):
    product_description: str
    recent_news: list[str]
    target_demographics: str
    industry: str
    results: dict | None = None

    model_config = {"from_attributes": True}
