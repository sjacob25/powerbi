from sqlalchemy import Column, String, DateTime, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import JSON
from datetime import datetime
import os

Base = declarative_base()

class Report(Base):
    __tablename__ = 'reports'
    
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    environment = Column(String, nullable=False)
    instance = Column(String, nullable=False)
    data = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ReportPage(Base):
    __tablename__ = 'report_pages'
    
    id = Column(String, primary_key=True)
    report_id = Column(String, nullable=False)
    user_id = Column(String, nullable=False)
    data = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

def get_engine():
    db_url = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/powerbi_db')
    return create_engine(db_url)

def create_tables():
    engine = get_engine()
    Base.metadata.create_all(engine)
