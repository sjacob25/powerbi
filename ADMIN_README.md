# Config-Based Power BI Administration

## Overview

This system implements a **declarative, config-driven approach** to Power BI administration, similar to Kubernetes. Instead of making direct changes through the admin UI or API, all administrative actions are defined in configuration files and reconciled automatically.

## Core Concept

### Traditional Approach (Imperative)
```
Admin UI → Direct API Calls → Power BI Changes
```

### Our Approach (Declarative)
```
Config File → Reconciler → Planned Actions → Power BI Changes
```

## Key Benefits

### 1. **Configuration Management**
- All Power BI infrastructure defined as code
- Version control for all administrative changes
- Audit trail of what changed and when

### 2. **Desired State Management**
- Define what you want, not how to get there
- System automatically determines required actions
- Consistent state across environments

### 3. **Replayable & Rebuilable**
- Recreate entire Power BI setup from config files
- Disaster recovery through config replay
- Environment promotion (dev → qa → prod)

### 4. **Safety & Control**
- Admin UI locked down - no direct changes
- All changes go through code review process
- Dry-run capability to preview changes

### 5. **GitOps Workflow**
- Infrastructure changes via pull requests
- Automated deployment pipelines
- Rollback capability through git history

## How It Works

### 1. Define Desired State
Edit `admin/desired_state.json` to specify:
- Workspaces and their configuration
- Folders and organization
- Security permissions
- Refresh schedules
- Reports and datasets

### 2. Reconciliation Process
The reconciler:
1. Reads desired state from config
2. Fetches current state from Power BI
3. Calculates difference (drift detection)
4. Plans required actions
5. Applies changes (create-only in Phase 1)

### 3. API Endpoints

#### Plan Changes (Dry Run)
```bash
curl -X POST http://localhost:5000/admin/reconcile \
  -H "Content-Type: application/json" \
  -d '{"config_path": "admin/desired_state.json"}'
```

#### Apply Changes
```bash
curl -X POST http://localhost:5000/admin/apply \
  -H "Content-Type: application/json" \
  -d '{"config_path": "admin/desired_state.json", "dry_run": false}'
```

#### Get Current State
```bash
curl http://localhost:5000/admin/current-state
```

## Configuration Schema

```json
{
  "workspaces": [
    {
      "id": "workspace-1",
      "name": "Dev Team1 Workspace",
      "environment": "dev",
      "instance": "team1",
      "folders": [...],
      "security": {...},
      "refresh_schedules": [...]
    }
  ],
  "reports": [...],
  "datasets": [...]
}
```

## Workflow Example

### 1. Developer Workflow
```bash
# 1. Edit config file
vim admin/desired_state.json

# 2. Test changes locally
curl -X POST localhost:5000/admin/reconcile

# 3. Commit and push
git add admin/desired_state.json
git commit -m "Add new workspace for Team2"
git push origin feature/team2-workspace
```

### 2. CI/CD Pipeline
```yaml
# .github/workflows/powerbi-admin.yml
- name: Validate Config
  run: python -m admin.reconciler validate

- name: Plan Changes
  run: curl -X POST $API_URL/admin/reconcile

- name: Apply Changes (on merge to main)
  run: curl -X POST $API_URL/admin/apply
```

## Phase 1 Limitations

- **Create-only operations** (no deletes)
- Basic workspace creation
- Folder and security configuration (planned)
- Refresh schedule management (planned)

## Security Model

1. **Admin UI Access**: Restricted to read-only
2. **API Access**: Authenticated service accounts only
3. **Config Changes**: Through code review process
4. **Audit Trail**: All changes logged and versioned

## Comparison to Kubernetes

| Kubernetes | Power BI Admin System |
|------------|----------------------|
| kubectl apply | POST /admin/apply |
| YAML manifests | JSON config files |
| Controllers | Reconciler |
| Desired state | desired_state.json |
| kubectl diff | GET /admin/reconcile |

This approach brings **Infrastructure as Code** principles to Power BI administration, ensuring consistency, repeatability, and proper change management.
