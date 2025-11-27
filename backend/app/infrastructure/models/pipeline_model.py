from sqlalchemy import JSON, Column, DateTime, Integer, String
from sqlalchemy.sql import func

from app.infrastructure.database.base import Base


class PipelineModel(Base):
    __tablename__ = "pipelines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    steps = Column(JSON, nullable=False)  # List of step configs
    terminal_rules = Column(JSON, nullable=False)  # List of terminal rules
    created_at = Column(DateTime(timezone=True), server_default=func.now())
