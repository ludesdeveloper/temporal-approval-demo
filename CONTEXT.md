# Architecture Context

## Business Flow

```
Requester submits request (name + reason)
        │
        ▼
Gets Workflow ID back immediately — no blocking
        │
        ▼
Request is PENDING — waiting for approver decision
        │
        ├──► Approver APPROVES ──► Requester checks status → APPROVED
        │
        └──► Approver REJECTS  ──► Requester checks status → REJECTED
```

Requester and approver are fully decoupled — submission does not block.

## What We Built

A simple approval app using Temporal as the orchestration engine, FastAPI as the backend, and a plain HTML/JS frontend served from the same server.

## Stack

| Component | Technology | Purpose |
|---|---|---|
| Workflow Engine | Temporal (local dev) | Orchestrates approval state, persists history |
| Database | SQLite (`temporal.db`) | Stores workflow event history |
| Worker | Python (`worker.py`) | Executes workflow and activity logic |
| API | FastAPI (`api.py`) | Submit, list, check status, approve, reject |
| UI | HTML/JS (`static/index.html`) | Browser interface for requester and approver — includes Temporal explanations and links |
| Requester CLI | Python (`starter.py`) | Alternative CLI to submit a request |

## Temporal Concepts Used

### Workflow
`ApprovalWorkflow` in `workflows.py` — defines the business process. It starts, then **blocks and waits** indefinitely for a signal. No polling. No cron. Temporal persists the waiting state to the database.

### Signal
The approver sends an `approve` or `reject` signal via the FastAPI endpoint. Temporal delivers this signal into the running workflow, which then unblocks and continues.

### Activity
`notify_requester` in `activities.py` — side-effect logic (printing/notifying) is isolated here. Activities can be retried independently without re-running the whole workflow.

### Worker
Connects to Temporal server, registers the workflow and activity, and polls the task queue for work. Stateless — can crash and restart freely.

## Data Flow

```
Requester
  └─► starter.py OR POST /requests
        └─► Temporal Server (localhost:7233)
              └─► Starts ApprovalWorkflow
              └─► Returns workflow_id immediately ──► Requester exits

Requester (later)
  └─► GET /requests/{workflow_id}
        └─► Returns status (pending / completed) + result if done

Approver
  └─► GET  /requests              (lists all pending workflows)
  └─► POST /requests/{id}/approve (sends approve signal)
  └─► POST /requests/{id}/reject  (sends reject signal)
        └─► Temporal Server
              └─► Delivers signal to waiting workflow
                    └─► Workflow unblocks → runs notify_requester activity → completes
```

## Why Temporal

- Workflow state survives worker crashes and server restarts (event sourcing)
- No manual state management — no flags in DB, no polling loops
- Full audit trail of every event stored automatically
- Signals allow external systems to interact with long-running workflows

## Key Design Decisions

- `start_workflow` (not `execute_workflow`) used so the workflow ID is returned immediately and the caller exits — submission is fire-and-forget
- Requester checks result later via `GET /requests/{workflow_id}` — fully decoupled from submission
- Activities are used for side effects (notify) so they can be retried independently
- Task queue named `approval-task-queue` to separate from any other workflows
