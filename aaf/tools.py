"""Deterministic in-memory mock tool. Never creates an external reminder."""
from uuid import uuid4

class MockReminderTool:
    def __init__(self, fail=False):
        self.fail = fail
        self.calls = {}

    def execute(self, request_id, pet):
        # Idempotent per request, including retries.
        if request_id in self.calls:
            return self.calls[request_id].copy()
        if self.fail:
            raise RuntimeError("synthetic tool failure")
        receipt = {"kind": "SIMULATED_REMINDER", "created": True,
                   "external_effect": False, "tool": "mock.reminder.create",
                   "request_id": request_id, "pet": pet,
                   "receipt_id": str(uuid4())}
        self.calls[request_id] = receipt
        return receipt.copy()
