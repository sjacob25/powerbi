# Power BI Report API Service

Flask REST API that abstracts Power BI Report API calls with multi-cluster configuration.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
export POWERBI_USERNAME=your_username
export POWERBI_PASSWORD=your_password
```

3. Update `config.json` with your workspace IDs and URLs

4. Run the service:
```bash
python app.py
```

## API Endpoints

- `GET /reports?user_id=<user_id>` - Get all reports
- `GET /reports/<report_id>?user_id=<user_id>` - Get specific report
- `GET /reports/<report_id>/pages?user_id=<user_id>` - Get report pages
- `GET /health` - Health check

## Configuration

The service uses `config.json` to map users to environments and instances. Each user is automatically routed to their configured Power BI workspace based on their environment (dev/qa/prod) and instance (team1/generic).

## Example Usage

```bash
curl "http://localhost:5000/reports?user_id=user1"
curl "http://localhost:5000/reports/report-123?user_id=user2"
```
