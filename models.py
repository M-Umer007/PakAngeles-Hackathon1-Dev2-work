from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    original_filename = Column(String, nullable=False)
    status = Column(String, default="uploaded")  # uploaded, analyzing, building, completed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    apk_path = Column(String, nullable=True)
    error_message = Column(String, nullable=True)