# Power BI Admin API Service

Flask REST API with two-phase configuration management for Power BI administration.

## Architecture

**Two-Phase System:**
1. **Configuration API** - Users submit requests → Database storage
2. **Reconciliation** - Database configs → Power BI application

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
export POWERBI_USERNAME=your_username
export POWERBI_PASSWORD=your_password
export DATABASE_URL=postgresql://user:password@localhost/powerbi_db
```

3. Run the service:
```bash
python app.py
```

## API Endpoints

### Power BI Reports
- `GET /reports?user_id=<user_id>` - Get all reports
- `GET /reports/<report_id>?user_id=<user_id>` - Get specific report
- `GET /reports/<report_id>/pages?user_id=<user_id>` - Get report pages
- `GET /health` - Health check

### Configuration Management
- `POST /config/workspaces` - Create workspace configuration
- `POST /config/reports` - Create report configuration
- `POST /config/datasets` - Create dataset configuration
- `GET /config/workspaces` - Get all workspace configurations
- `GET /config/pending` - Get pending configurations

### Administration
- `POST /admin/reconcile` - Apply pending configurations to Power BI
- `GET /admin/status` - Get reconciliation status

## Configuration Workflow

### 1. Submit Configuration Request
```bash
curl -X POST http://localhost:5000/config/workspaces \
  -H "Content-Type: application/json" \
  -d '{
    "id": "workspace-1",
    "name": "Analytics Team",
    "environment": "prod",
    "instance": "team1"
  }'
```

### 2. Review Pending Changes
```bash
curl http://localhost:5000/config/pending
```

### 3. Apply to Power BI
```bash
curl -X POST http://localhost:5000/admin/reconcile \
  -d '{"dry_run": false}'
```

## Benefits

- **Audit Trail**: All changes tracked in database
- **Controlled Deployment**: Two-phase approval process
- **Status Tracking**: Monitor configuration application
- **Rollback Capability**: Database-stored configuration history

See `TWO_PHASE_README.md` for detailed architecture documentation.
