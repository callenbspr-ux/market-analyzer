import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, JSON
from app.database import Base


class CompetitorAnalysis(Base):
    __tablename__ = "competitor_analyses"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    your_brand = Column(String, nullable=False)
    your_position = Column(String, default="")
    competitors = Column(JSON, default=list)  # [{name, position, recent_moves}]
    market_context = Column(Text, default="")
    audience_type = Column(String, default="general")

    # MiroFish references
    mirofish_project_id = Column(String, nullable=True)
    mirofish_simulation_id = Column(String, nullable=True)
    mirofish_report_id = Column(String, nullable=True)

    status = Column(String, default="created")
    error_message = Column(Text, nullable=True)
    progress = Column(Integer, default=0)
    results = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
