from flask import Blueprint, request, jsonify
from .reconciler import PowerBIReconciler
import os

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/reconcile', methods=['POST'])
def reconcile_config():
    """Reconcile desired state configuration"""
    try:
        config_path = request.json.get('config_path', 'admin/desired_state.json')
        
        reconciler = PowerBIReconciler()
        actions = reconciler.reconcile(config_path)
        
        return jsonify({
            'status': 'success',
            'actions_planned': actions
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/apply', methods=['POST'])
def apply_config():
    """Apply configuration changes"""
    try:
        config_path = request.json.get('config_path', 'admin/desired_state.json')
        dry_run = request.json.get('dry_run', False)
        
        reconciler = PowerBIReconciler()
        actions = reconciler.reconcile(config_path)
        
        if dry_run:
            return jsonify({
                'status': 'dry_run',
                'actions_planned': actions
            })
        
        results = reconciler.apply_changes(actions)
        
        return jsonify({
            'status': 'applied',
            'results': results
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/current-state', methods=['GET'])
def get_current_state():
    """Get current Power BI state"""
    try:
        reconciler = PowerBIReconciler()
        current_state = reconciler.get_current_state()
        
        return jsonify({
            'status': 'success',
            'current_state': current_state
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
