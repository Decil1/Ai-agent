import os
from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, Text, create_engine, func
from sqlalchemy.orm import declarative_base, sessionmaker

url = os.getenv("DATABASE_URL", "sqlite:///./local.db").replace("postgresql://", "postgresql+psycopg://")
engine = create_engine(url, pool_pre_ping=True)
Session = sessionmaker(engine)
Base = declarative_base()

class Setting(Base):
    __tablename__ = "settings"
    key = Column(String(40), primary_key=True)
    value = Column(JSON, nullable=False)

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True)
    url = Column(String(1000), unique=True, nullable=False)
    company = Column(String(200))
    title = Column(String(300))
    location = Column(String(300))
    description = Column(Text)
    match = Column(JSON)
    found_at = Column(DateTime, server_default=func.now())

class Application(Base):
    __tablename__ = "applications"
    id = Column(Integer, primary_key=True)
    job_id = Column(ForeignKey("jobs.id"), unique=True, nullable=False)
    status = Column(String(30), default="Awaiting Approval")
    documents = Column(Text)
    warnings = Column(JSON)
    notes = Column(Text, default="")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
