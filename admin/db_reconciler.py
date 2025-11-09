import requests
from sqlalchemy.orm import sessionmaker
from models.config_models import WorkspaceConfig, ReportConfig, DatasetConfig, Base
from models.powerbi_models import get_engine
from datetime import datetime
import os
import base64

class DatabaseReconciler:
    def __init__(self):
        self.base_url = "https://api.powerbi.com/v1.0/myorg"
        self.headers = self._get_auth_header()
        self.session = self._get_session()
    
    def _get_auth_header(self):
        username = os.getenv('POWERBI_USERNAME')
        password = os.getenv('POWERBI_PASSWORD')
        credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
        return {'Authorization': f'Basic {credentials}', 'Content-Type': 'application/json'}
    
    def _get_session(self):
        engine = get_engine()
        Base.metadata.create_all(engine)
        Session = sessionmaker(bind=engine)
        return Session()
    
    def get_pending_configs(self):
        """Get all pending configurations from database"""
        pending_workspaces = self.session.query(WorkspaceConfig).filter_by(status='pending').all()
        pending_reports = self.session.query(ReportConfig).filter_by(status='pending').all()
        pending_datasets = self.session.query(DatasetConfig).filter_by(status='pending').all()
        
        return {
            'workspaces': pending_workspaces,
            'reports': pending_reports,
            'datasets': pending_datasets
        }
    
    def get_current_powerbi_state(self):
        """Fetch current Power BI state"""
        try:
            response = requests.get(f"{self.base_url}/groups", headers=self.headers)
            workspaces = response.json().get('value', [])
            return {ws['id']: ws for ws in workspaces}
        except Exception as e:
            print(f"Error fetching Power BI state: {e}")
            return {}
    
    def reconcile_workspaces(self):
        """Reconcile pending workspace configurations"""
        pending = self.get_pending_configs()
        current_workspaces = self.get_current_powerbi_state()
        results = {'success': [], 'errors': []}
        
        for workspace_config in pending['workspaces']:
            try:
                if workspace_config.id not in current_workspaces:
                    # Create workspace
                    payload = {'name': workspace_config.name}
                    response = requests.post(f"{self.base_url}/groups", 
                                           json=payload, headers=self.headers)
                    
                    if response.status_code == 200:
                        workspace_config.status = 'applied'
                        results['success'].append(f"Created workspace: {workspace_config.name}")
                    else:
                        workspace_config.status = 'error'
                        results['errors'].append(f"Failed to create workspace {workspace_config.name}: {response.text}")
                else:
                    # Workspace exists, mark as applied
                    workspace_config.status = 'applied'
                    results['success'].append(f"Workspace {workspace_config.name} already exists")
                
                workspace_config.updated_at = datetime.utcnow()
                
            except Exception as e:
                workspace_config.status = 'error'
                results['errors'].append(f"Error processing workspace {workspace_config.name}: {str(e)}")
        
        self.session.commit()
        return results
    
    def reconcile_all(self):
        """Reconcile all pending configurations"""
        results = {
            'workspaces': self.reconcile_workspaces(),
            'reports': {'success': [], 'errors': ['Report reconciliation not implemented yet']},
            'datasets': {'success': [], 'errors': ['Dataset reconciliation not implemented yet']}
        }
        
        return results
    
    def mark_config_status(self, config_type, config_id, status):
        """Update configuration status"""
        if config_type == 'workspace':
            config = self.session.query(WorkspaceConfig).filter_by(id=config_id).first()
        elif config_type == 'report':
            config = self.session.query(ReportConfig).filter_by(id=config_id).first()
        elif config_type == 'dataset':
            config = self.session.query(DatasetConfig).filter_by(id=config_id).first()
        
        if config:
            config.status = status
            config.updated_at = datetime.utcnow()
            self.session.commit()
    
    def close(self):
        self.session.close()
