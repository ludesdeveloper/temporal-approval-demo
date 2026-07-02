from temporalio import activity


@activity.defn
async def notify_requester(data: dict) -> str:
    requester = data["requester"]
    decision = data["decision"]
    comment = data["comment"]
    print(f"[NOTIFY] {requester}: your request was {decision}. Comment: '{comment}'")
    return f"Notified {requester}"
