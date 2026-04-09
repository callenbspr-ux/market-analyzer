import datetime
from sqlalchemy import Column, String, Text, DateTime, JSON
from app.database import Base


class Report(Base):
    __tablename__ = "reports"

    id = Column(String, primary_key=True)
    simulation_type = Column(String, nullable=False)  # campaign, sentiment, competitor
    source_id = Column(String, nullable=False)  # campaign/sentiment/competitor analysis ID
    mirofish_report_id = Column(String, nullable=True)
    mirofish_simulation_id = Column(String, nullable=True)

    title = Column(String, default="")
    content_markdown = Column(Text, nullable=True)
    sections = Column(JSON, nullable=True)
    chat_history = Column(JSON, default=list)

    status = Column(String, default="pending")  # pending, generating, completed, failed
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
