from sqlalchemy import Column, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import JSON
from datetime import datetime

Base = declarative_base()

class WorkspaceConfig(Base):
    __tablename__ = 'workspace_configs'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    environment = Column(String, nullable=False)
    instance = Column(String, nullable=False)
    folders = Column(JSON, default=[])
    security = Column(JSON, default={})
    refresh_schedules = Column(JSON, default=[])
    status = Column(String, default='pending')  # pending, applied, error
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ReportConfig(Base):
    __tablename__ = 'report_configs'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    workspace_id = Column(String, nullable=False)
    folder = Column(String)
    security = Column(JSON, default={})
    status = Column(String, default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class DatasetConfig(Base):
    __tablename__ = 'dataset_configs'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    workspace_id = Column(String, nullable=False)
    refresh_enabled = Column(Boolean, default=True)
    status = Column(String, default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
