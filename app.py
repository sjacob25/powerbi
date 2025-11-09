import os
import json
import requests
from flask import Flask, request, jsonify
from functools import wraps
import base64
from admin.admin_api import admin_bp
from admin.config_api import config_bp

app = Flask(__name__)
app.register_blueprint(admin_bp)
app.register_blueprint(config_bp)

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

def get_auth_header():
    username = os.getenv('POWERBI_USERNAME')
    password = os.getenv('POWERBI_PASSWORD')
    if not username or not password:
        raise ValueError("POWERBI_USERNAME and POWERBI_PASSWORD environment variables required")
    
    credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
    return {'Authorization': f'Basic {credentials}'}

def get_user_config(user_id):
    user_config = config['users'].get(user_id)
    if not user_config:
        raise ValueError(f"User {user_id} not found in configuration")
    
    env = user_config['environment']
    instance = user_config['instance']
    cluster_config = config['clusters'][env][instance]
    
    return {
        'base_url': cluster_config['base_url'],
        'workspace_id': cluster_config['workspace_id']
    }

@app.route('/reports', methods=['GET'])
def get_reports():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id parameter required'}), 400
    
    try:
        user_config = get_user_config(user_id)
        url = f"{user_config['base_url']}/groups/{user_config['workspace_id']}/reports"
        
        response = requests.get(url, headers=get_auth_header())
        return jsonify(response.json()), response.status_code
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/reports/<report_id>', methods=['GET'])
def get_report(report_id):
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id parameter required'}), 400
    
    try:
        user_config = get_user_config(user_id)
        url = f"{user_config['base_url']}/groups/{user_config['workspace_id']}/reports/{report_id}"
        
        response = requests.get(url, headers=get_auth_header())
        return jsonify(response.json()), response.status_code
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/reports/<report_id>/pages', methods=['GET'])
def get_report_pages(report_id):
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id parameter required'}), 400
    
    try:
        user_config = get_user_config(user_id)
        url = f"{user_config['base_url']}/groups/{user_config['workspace_id']}/reports/{report_id}/pages"
        
        response = requests.get(url, headers=get_auth_header())
        return jsonify(response.json()), response.status_code
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
