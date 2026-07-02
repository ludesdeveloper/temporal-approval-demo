import asyncio
from temporalio.client import Client
from temporalio.worker import Worker
from temporalio import workflow

with workflow.unsafe.imports_passed_through():
    from workflows import ApprovalWorkflow
    from activities import notify_requester


async def main():
    client = await Client.connect("localhost:7233")
    worker = Worker(
        client,
        task_queue="approval-task-queue",
        workflows=[ApprovalWorkflow],
        activities=[notify_requester],
    )
    print("Worker started.")
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
