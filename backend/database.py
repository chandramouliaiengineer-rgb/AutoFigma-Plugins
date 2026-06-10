from sqlalchemy import create_engine, Column, String, Text, DateTime, inspect, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid

engine = create_engine("sqlite:///./jobs.db")
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    idea = Column(Text)
    prd = Column(Text)
    spec = Column(Text)
    code = Column(Text)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(engine)

inspector = inspect(engine)
if "jobs" in inspector.get_table_names():
    existing_columns = {column["name"] for column in inspector.get_columns("jobs")}
    if "code" not in existing_columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE jobs ADD COLUMN code TEXT"))