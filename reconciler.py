import json
import requests
from typing import Dict, List
import os

class PowerBIReconciler:
    def __init__(self):
        self.base_url = "https://api.powerbi.com/v1.0/myorg"
        self.headers = self._get_auth_header()
    
    def _get_auth_header(self):
        username = os.getenv('POWERBI_USERNAME')
        password = os.getenv('POWERBI_PASSWORD')
        import base64
        credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
        return {'Authorization': f'Basic {credentials}', 'Content-Type': 'application/json'}
    
    def load_desired_state(self, config_path: str) -> Dict:
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def get_current_state(self) -> Dict:
        """Fetch current Power BI state"""
        current = {
            'workspaces': self._get_workspaces(),
            'reports': [],
            'datasets': []
        }
        
        for workspace in current['workspaces']:
            workspace_id = workspace['id']
            current['reports'].extend(self._get_reports(workspace_id))
            current['datasets'].extend(self._get_datasets(workspace_id))
        
        return current
    
    def _get_workspaces(self) -> List[Dict]:
        response = requests.get(f"{self.base_url}/groups", headers=self.headers)
        return response.json().get('value', [])
    
    def _get_reports(self, workspace_id: str) -> List[Dict]:
        response = requests.get(f"{self.base_url}/groups/{workspace_id}/reports", headers=self.headers)
        reports = response.json().get('value', [])
        for report in reports:
            report['workspace_id'] = workspace_id
        return reports
    
    def _get_datasets(self, workspace_id: str) -> List[Dict]:
        response = requests.get(f"{self.base_url}/groups/{workspace_id}/datasets", headers=self.headers)
        datasets = response.json().get('value', [])
        for dataset in datasets:
            dataset['workspace_id'] = workspace_id
        return datasets
    
    def reconcile(self, config_path: str) -> Dict:
        """Reconcile desired state with current state"""
        desired = self.load_desired_state(config_path)
        current = self.get_current_state()
        
        actions = {
            'workspaces_to_create': [],
            'folders_to_create': [],
            'security_to_update': [],
            'schedules_to_create': []
        }
        
        # Find missing workspaces
        current_workspace_ids = {ws['id'] for ws in current['workspaces']}
        for workspace in desired['workspaces']:
            if workspace['id'] not in current_workspace_ids:
                actions['workspaces_to_create'].append(workspace)
            else:
                # Check folders and security for existing workspaces
                actions['folders_to_create'].extend(workspace.get('folders', []))
                if 'security' in workspace:
                    actions['security_to_update'].append({
                        'workspace_id': workspace['id'],
                        'security': workspace['security']
                    })
                actions['schedules_to_create'].extend(workspace.get('refresh_schedules', []))
        
        return actions
    
    def apply_changes(self, actions: Dict) -> Dict:
        """Apply reconciliation actions (create-only, no deletes)"""
        results = {'success': [], 'errors': []}
        
        # Create workspaces
        for workspace in actions['workspaces_to_create']:
            try:
                payload = {'name': workspace['name']}
                response = requests.post(f"{self.base_url}/groups", 
                                       json=payload, headers=self.headers)
                if response.status_code == 200:
                    results['success'].append(f"Created workspace: {workspace['name']}")
                else:
                    results['errors'].append(f"Failed to create workspace {workspace['name']}: {response.text}")
            except Exception as e:
                results['errors'].append(f"Error creating workspace {workspace['name']}: {str(e)}")
        
        # Note: Folders, security, and schedules would require additional API calls
        # This is a minimal implementation focusing on workspace creation
        
        return results
