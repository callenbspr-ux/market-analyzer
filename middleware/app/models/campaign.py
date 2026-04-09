import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, JSON
from app.database import Base


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    product_name = Column(String, nullable=False)
    company_name = Column(String, nullable=False)
    product_category = Column(String, default="")
    campaign_type = Column(String, default="social_media")
    campaign_description = Column(Text, default="")
    target_audience = Column(String, default="")
    key_messages = Column(JSON, default=list)
    channels = Column(JSON, default=list)
    budget_tier = Column(String, default="medium")
    audience_type = Column(String, default="general")
    market_context = Column(Text, default="")

    # MiroFish references
    mirofish_project_id = Column(String, nullable=True)
    mirofish_simulation_id = Column(String, nullable=True)
    mirofish_report_id = Column(String, nullable=True)

    # State
    status = Column(String, default="created")  # created, building_graph, simulating, generating_report, completed, failed
    error_message = Column(Text, nullable=True)
    progress = Column(Integer, default=0)  # 0-100

    # Results (cached from MiroFish)
    results = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
