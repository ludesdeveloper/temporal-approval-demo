# SOP — Running the Approval App

## Prerequisites

- Python 3.9+
- Temporal CLI — download from https://temporal.io/download and add to PATH

## First-Time Setup

**Create virtual environment:**

```bash
python -m venv env
```

**Activate virtual environment:**

| OS | Command |
|---|---|
| Windows (PowerShell) | `.\env\Scripts\Activate.ps1` |
| Mac / Linux | `source env/bin/activate` |

**Install dependencies:**

```bash
pip install -r requirements.txt
```

## Running the App

Open **3 terminals**, all in the project directory with the virtual environment activated.

### Terminal 1 — Temporal Server

```bash
temporal server start-dev --ui-port 8080 --db-filename temporal.db
```

Temporal UI available at: http://localhost:8080

### Terminal 2 — Worker

```bash
python worker.py
```

Keep this running. The worker processes workflows and activities.

### Terminal 3 — FastAPI + UI

```bash
uvicorn api:app --reload --port 8000
```

| URL | Purpose |
|---|---|
| http://localhost:8000 | Main UI (requester + approver) |
| http://localhost:8000/docs | Swagger API explorer |

## Using the UI

Open **http://localhost:8000** in a browser.

### Requester Tab
1. Fill in your name and reason, click **Submit Request**
2. Copy the workflow ID from the confirmation message
3. After each action, a **"What just happened in Temporal?"** panel appears — explaining what Temporal did internally with a direct link to that workflow in the Temporal UI
4. Paste workflow ID into **Check Request Status** anytime to see the decision

### Approver Tab
1. Click **Refresh** to load all pending requests
2. Each request shows a **"View in Temporal UI →"** link to inspect the workflow directly
3. Optionally enter a comment
4. Click **Approve** or **Reject** — a Temporal explanation panel appears after each decision

## Submitting via CLI (alternative)

```bash
python starter.py
```

Enter your name and reason. Prints workflow ID immediately and exits.

## Approving or Rejecting via API (alternative)

**Mac / Linux:**
```bash
# List pending requests
curl http://localhost:8000/requests

# Approve
curl -X POST http://localhost:8000/requests/{workflow_id}/approve \
  -H "Content-Type: application/json" \
  -d '{"comment": "Looks good"}'

# Reject
curl -X POST http://localhost:8000/requests/{workflow_id}/reject \
  -H "Content-Type: application/json" \
  -d '{"comment": "Not approved"}'
```

**Windows (PowerShell):**
```powershell
# List pending requests
Invoke-RestMethod http://localhost:8000/requests

# Approve
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/requests/{workflow_id}/approve" `
  -ContentType "application/json" `
  -Body '{"comment": "Looks good"}'

# Reject
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/requests/{workflow_id}/reject" `
  -ContentType "application/json" `
  -Body '{"comment": "Not approved"}'
```

## Restarting After a Stop

As long as you use `--db-filename temporal.db`, pending workflows survive server restarts.

```bash
# Restart server — workflows resume automatically
temporal server start-dev --ui-port 8080 --db-filename temporal.db

# Restart worker
python worker.py
```

Any workflow that was waiting for a signal will continue waiting — no data lost.

## Viewing the Database

Open `temporal.db` in VS Code using the **SQLite Viewer** extension. Key tables:

| Table | What it shows |
|---|---|
| `executions` | Raw workflow execution records |
| `executions_visibility` | Workflow status, start/close time (easier to read) |
