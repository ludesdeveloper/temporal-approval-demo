import asyncio
import uuid
from temporalio.client import Client


async def main():
    requester = input("Your name: ")
    reason = input("Reason for request: ")

    client = await Client.connect("localhost:7233")
    workflow_id = f"approval-{uuid.uuid4()}"

    await client.start_workflow(
        "ApprovalWorkflow",
        args=[requester, reason],
        id=workflow_id,
        task_queue="approval-task-queue",
    )

    print(f"Request submitted successfully.")
    print(f"Workflow ID: {workflow_id}")
    print(f"Check status: GET http://localhost:8000/requests/{workflow_id}")


if __name__ == "__main__":
    asyncio.run(main())
