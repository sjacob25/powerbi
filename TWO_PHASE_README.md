# Two-Phase Power BI Administration System

## Overview

This system implements a **two-phase approach** to Power BI administration where configuration changes go through a database before being applied to Power BI, similar to how database migrations work.

## Architecture Flow

```
User Request → Config API → Database → Reconciler → Power BI
```

### Phase 1: Configuration Storage
Users submit configuration requests through API endpoints that store the desired state in a PostgreSQL database with `pending` status.

### Phase 2: Reconciliation
A separate reconciliation process reads pending configurations from the database and applies them to Power BI, updating the status to `applied` or `error`.

## Key Benefits

1. **Audit Trail**: All configuration changes are stored in database with timestamps
2. **Rollback Capability**: Previous configurations remain in database
3. **Batch Processing**: Multiple changes can be reconciled together
4. **Status Tracking**: Each configuration has a status (pending/applied/error)
5. **Decoupled Operations**: Configuration requests are separate from Power BI operations

## API Endpoints

### Configuration Management
```bash
# Create workspace configuration
POST /config/workspaces
{
  "id": "workspace-1",
  "name": "Dev Team Workspace",
  "environment": "dev",
  "instance": "team1",
  "folders": [{"name": "Reports"}],
  "security": {"admins": ["admin@company.com"]}
}

# Create report configuration  
POST /config/reports
{
  "id": "report-1",
  "name": "Sales Dashboard",
  "workspace_id": "workspace-1",
  "folder": "Reports"
}

# Get all workspace configurations
GET /config/workspaces

# Get pending configurations
GET /config/pending
```

### Reconciliation
```bash
# Dry run - see what would be applied
POST /admin/reconcile
{"dry_run": true}

# Apply pending configurations
POST /admin/reconcile  
{"dry_run": false}

# Check reconciliation status
GET /admin/status
```

## Database Schema

### WorkspaceConfig
- `id`: Workspace identifier
- `name`: Workspace name
- `environment`: dev/qa/prod
- `instance`: team1/generic
- `folders`: JSON array of folder configurations
- `security`: JSON object with permissions
- `status`: pending/applied/error
- `created_at`, `updated_at`: Timestamps

### ReportConfig & DatasetConfig
Similar structure with relevant fields for each resource type.

## Workflow Example

### 1. User Creates Workspace Request
```bash
curl -X POST http://localhost:5000/config/workspaces \
  -H "Content-Type: application/json" \
  -d '{
    "id": "new-workspace",
    "name": "Analytics Team",
    "environment": "prod",
    "instance": "team1"
  }'
```
**Result**: Configuration stored in database with `status: pending`

### 2. Admin Reviews Pending Changes
```bash
curl http://localhost:5000/config/pending
```
**Result**: Shows all pending configurations waiting for reconciliation

### 3. Reconciliation Process
```bash
# Preview changes
curl -X POST http://localhost:5000/admin/reconcile \
  -d '{"dry_run": true}'

# Apply changes
curl -X POST http://localhost:5000/admin/reconcile \
  -d '{"dry_run": false}'
```
**Result**: Pending configurations are applied to Power BI, status updated to `applied`

## Benefits Over Direct API Calls

| Direct API | Two-Phase System |
|------------|------------------|
| Immediate execution | Controlled execution |
| No audit trail | Full audit trail |
| No rollback | Database rollback |
| No batching | Batch operations |
| No approval flow | Approval workflow |

## Status Tracking

Each configuration has a status:
- **pending**: Waiting for reconciliation
- **applied**: Successfully applied to Power BI
- **error**: Failed to apply (with error details)

This allows for:
- Monitoring failed operations
- Retrying failed configurations
- Tracking what's been applied vs what's pending

## Future Enhancements

1. **Approval Workflow**: Add approval step before reconciliation
2. **Scheduled Reconciliation**: Automatic reconciliation on schedule
3. **Rollback Operations**: Revert to previous configurations
4. **Conflict Resolution**: Handle conflicting configuration changes
5. **Notification System**: Alert on reconciliation success/failure
