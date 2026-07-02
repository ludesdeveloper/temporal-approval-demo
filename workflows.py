from datetime import timedelta
from temporalio import workflow

with workflow.unsafe.imports_passed_through():
    from activities import notify_requester


@workflow.defn
class ApprovalWorkflow:
    def __init__(self):
        self._decision = None
        self._comment = ""

    @workflow.signal
    async def approve(self, comment: str = ""):
        self._decision = "approved"
        self._comment = comment

    @workflow.signal
    async def reject(self, comment: str = ""):
        self._decision = "rejected"
        self._comment = comment

    @workflow.run
    async def run(self, requester: str, reason: str) -> dict:
        await workflow.wait_condition(lambda: self._decision is not None)

        await workflow.execute_activity(
            notify_requester,
            {"requester": requester, "decision": self._decision, "comment": self._comment},
            schedule_to_close_timeout=timedelta(seconds=10),
        )

        return {"decision": self._decision, "comment": self._comment}
