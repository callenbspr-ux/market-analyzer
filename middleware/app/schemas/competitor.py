from __future__ import annotations

from pydantic import BaseModel, Field


class CompetitorInput(BaseModel):
    name: str
    position: str = ""
    recent_moves: list[str] = Field(default_factory=list)


class CompetitorAnalysisCreate(BaseModel):
    name: str = Field(..., description="Analysis name")
    your_brand: str = Field(..., description="Your brand name")
    your_position: str = Field(default="", description="Your market position")
    competitors: list[CompetitorInput] = Field(..., min_length=1, max_length=5)
    market_context: str = Field(default="")
    audience_type: str = Field(default="general")
    max_rounds: int = Field(default=10, ge=2, le=30)


class CompetitorAnalysisResponse(BaseModel):
    id: str
    name: str
    your_brand: str
    status: str
    progress: int
    error_message: str | None = None
    created_at: str

    model_config = {"from_attributes": True}


class CompetitorAnalysisDetail(CompetitorAnalysisResponse):
    your_position: str
    competitors: list[dict]
    market_context: str
    results: dict | None = None

    model_config = {"from_attributes": True}
