import asyncio
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from temporalio.client import Client
from temporalio.service import RPCError

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return FileResponse("static/index.html")
temporal_client: Client = None


@app.on_event("startup")
async def startup():
    global temporal_client
    temporal_client = await Client.connect("localhost:7233")


class SubmitRequest(BaseModel):
    requester: str
    reason: str


class DecisionRequest(BaseModel):
    comment: str = ""


@app.post("/requests")
async def submit_request(body: SubmitRequest):
    workflow_id = f"approval-{uuid.uuid4()}"
    await temporal_client.start_workflow(
        "ApprovalWorkflow",
        args=[body.requester, body.reason],
        id=workflow_id,
        task_queue="approval-task-queue",
    )
    return {"workflow_id": workflow_id, "status": "pending"}


@app.get("/requests")
async def list_requests():
    workflows = []
    async for wf in temporal_client.list_workflows('WorkflowType="ApprovalWorkflow" AND ExecutionStatus="Running"'):
        workflows.append({
            "workflow_id": wf.id,
            "run_id": wf.run_id,
            "start_time": wf.start_time.isoformat(),
        })
    return workflows


@app.get("/requests/{workflow_id}")
async def get_request(workflow_id: str):
    try:
        handle = temporal_client.get_workflow_handle(workflow_id)
        desc = await handle.describe()
        status = str(desc.status.name).lower()
        result = None
        if status == "completed":
            result = await handle.result()
        return {
            "workflow_id": workflow_id,
            "status": status,
            "start_time": desc.start_time.isoformat(),
            "close_time": desc.close_time.isoformat() if desc.close_time else None,
            "result": result,
        }
    except RPCError:
        raise HTTPException(status_code=404, detail="Workflow not found")


@app.post("/requests/{workflow_id}/approve")
async def approve(workflow_id: str, body: DecisionRequest):
    handle = temporal_client.get_workflow_handle(workflow_id)
    await handle.signal("approve", body.comment)
    return {"status": "approved", "workflow_id": workflow_id}


@app.post("/requests/{workflow_id}/reject")
async def reject(workflow_id: str, body: DecisionRequest):
    handle = temporal_client.get_workflow_handle(workflow_id)
    await handle.signal("reject", body.comment)
    return {"status": "rejected", "workflow_id": workflow_id}
