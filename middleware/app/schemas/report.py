from __future__ import annotations

from pydantic import BaseModel, Field


class ReportResponse(BaseModel):
    id: str
    simulation_type: str
    source_id: str
    title: str
    status: str
    created_at: str

    model_config = {"from_attributes": True}


class ReportDetail(ReportResponse):
    content_markdown: str | None = None
    sections: list | None = None
    mirofish_report_id: str | None = None

    model_config = {"from_attributes": True}


class ReportChatRequest(BaseModel):
    message: str = Field(..., description="Question to ask the report agent")


class ReportChatResponse(BaseModel):
    response: str
    simulation_id: str
