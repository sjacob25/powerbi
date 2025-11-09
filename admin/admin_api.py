from flask import Blueprint, request, jsonify
from .db_reconciler import DatabaseReconciler

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/reconcile', methods=['POST'])
def reconcile_pending():
    """Reconcile all pending configurations from database"""
    try:
        dry_run = request.json.get('dry_run', True) if request.json else True
        
        reconciler = DatabaseReconciler()
        
        if dry_run:
            pending = reconciler.get_pending_configs()
            result = {
                'status': 'dry_run',
                'pending_changes': {
                    'workspaces': len(pending['workspaces']),
                    'reports': len(pending['reports']),
                    'datasets': len(pending['datasets'])
                }
            }
        else:
            results = reconciler.reconcile_all()
            result = {
                'status': 'applied',
                'results': results
            }
        
        reconciler.close()
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/status', methods=['GET'])
def get_reconciliation_status():
    """Get status of all configurations"""
    try:
        reconciler = DatabaseReconciler()
        pending = reconciler.get_pending_configs()
        
        result = {
            'pending_workspaces': len(pending['workspaces']),
            'pending_reports': len(pending['reports']),
            'pending_datasets': len(pending['datasets'])
        }
        
        reconciler.close()
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
