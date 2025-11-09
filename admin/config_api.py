from flask import Blueprint, request, jsonify
from sqlalchemy.orm import sessionmaker
from models.config_models import WorkspaceConfig, ReportConfig, DatasetConfig, Base
from models.powerbi_models import get_engine
from datetime import datetime

config_bp = Blueprint('config', __name__, url_prefix='/config')

def get_session():
    engine = get_engine()
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()

@config_bp.route('/workspaces', methods=['POST'])
def create_workspace_config():
    """Create or update workspace configuration"""
    try:
        data = request.json
        session = get_session()
        
        workspace = session.query(WorkspaceConfig).filter_by(id=data['id']).first()
        if workspace:
            workspace.name = data['name']
            workspace.environment = data['environment']
            workspace.instance = data['instance']
            workspace.folders = data.get('folders', [])
            workspace.security = data.get('security', {})
            workspace.refresh_schedules = data.get('refresh_schedules', [])
            workspace.status = 'pending'
            workspace.updated_at = datetime.utcnow()
        else:
            workspace = WorkspaceConfig(**data, status='pending')
            session.add(workspace)
        
        session.commit()
        session.close()
        
        return jsonify({'status': 'success', 'workspace_id': workspace.id})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/reports', methods=['POST'])
def create_report_config():
    """Create or update report configuration"""
    try:
        data = request.json
        session = get_session()
        
        report = session.query(ReportConfig).filter_by(id=data['id']).first()
        if report:
            report.name = data['name']
            report.workspace_id = data['workspace_id']
            report.folder = data.get('folder')
            report.security = data.get('security', {})
            report.status = 'pending'
            report.updated_at = datetime.utcnow()
        else:
            report = ReportConfig(**data, status='pending')
            session.add(report)
        
        session.commit()
        session.close()
        
        return jsonify({'status': 'success', 'report_id': report.id})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/datasets', methods=['POST'])
def create_dataset_config():
    """Create or update dataset configuration"""
    try:
        data = request.json
        session = get_session()
        
        dataset = session.query(DatasetConfig).filter_by(id=data['id']).first()
        if dataset:
            dataset.name = data['name']
            dataset.workspace_id = data['workspace_id']
            dataset.refresh_enabled = data.get('refresh_enabled', True)
            dataset.status = 'pending'
            dataset.updated_at = datetime.utcnow()
        else:
            dataset = DatasetConfig(**data, status='pending')
            session.add(dataset)
        
        session.commit()
        session.close()
        
        return jsonify({'status': 'success', 'dataset_id': dataset.id})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/workspaces', methods=['GET'])
def get_workspace_configs():
    """Get all workspace configurations"""
    try:
        session = get_session()
        workspaces = session.query(WorkspaceConfig).all()
        
        result = []
        for ws in workspaces:
            result.append({
                'id': ws.id,
                'name': ws.name,
                'environment': ws.environment,
                'instance': ws.instance,
                'folders': ws.folders,
                'security': ws.security,
                'refresh_schedules': ws.refresh_schedules,
                'status': ws.status,
                'updated_at': ws.updated_at.isoformat()
            })
        
        session.close()
        return jsonify({'workspaces': result})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/pending', methods=['GET'])
def get_pending_configs():
    """Get all pending configurations for reconciliation"""
    try:
        session = get_session()
        
        pending_workspaces = session.query(WorkspaceConfig).filter_by(status='pending').all()
        pending_reports = session.query(ReportConfig).filter_by(status='pending').all()
        pending_datasets = session.query(DatasetConfig).filter_by(status='pending').all()
        
        result = {
            'workspaces': [{'id': ws.id, 'name': ws.name, 'environment': ws.environment} for ws in pending_workspaces],
            'reports': [{'id': r.id, 'name': r.name, 'workspace_id': r.workspace_id} for r in pending_reports],
            'datasets': [{'id': d.id, 'name': d.name, 'workspace_id': d.workspace_id} for d in pending_datasets]
        }
        
        session.close()
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
