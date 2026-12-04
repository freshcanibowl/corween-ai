"""Synthetic, thread-safe demonstration engine. Not an authentication system."""
import hashlib
import json
from threading import RLock
from uuid import uuid4
from aaf.tools import MockReminderTool

class ValidationError(ValueError):
    pass

class DemoEngine:
    def __init__(self, tool=None):
        self.requests = {}
        self.events = []
        self.head = "0" * 64
        self.tool = tool if tool is not None else MockReminderTool()
        self.lock = RLock()
        self.keys = {} # (owner, idempotency_key) -> request id

    def _event(self, request_id, kind, actor):
        body = {"seq": len(self.events) + 1, "request_id": request_id,
                "kind": kind, "actor": actor, "prev_hash": self.head}
        body["hash"] = hashlib.sha256(json.dumps(body, sort_keys=True,
                    separators=(",", ":")).encode()).hexdigest()
        self.head = body["hash"]
        self.events.append(body)

    def _snapshot(self, rid):
        return json.loads(json.dumps(self.requests[rid]))

    def create(self, owner, pet, observation, idempotency_key=None):
        if not all(isinstance(v, str) and v.strip() and len(v) <= 500
                   for v in (owner, pet, observation)):
            raise ValidationError("owner, pet and observation must be nonempty short strings")
        if idempotency_key is not None and (not isinstance(idempotency_key, str)
             or not (1 <= len(idempotency_key) <= 128)):
            raise ValidationError("invalid idempotency key")
        with self.lock:
            key = (owner, idempotency_key) if idempotency_key is not None else None
            if key is not None and key in self.keys:
                old = self.requests[self.keys[key]]
                if (old['pet'], old['observation']) != (pet, observation):
                    raise ValidationError("idempotency key reused with different payload")
                return self._snapshot(old['id'])
            rid = str(uuid4())
            self.requests[rid] = {"id": rid, "owner": owner, "pet": pet,
                "observation": observation, "state": "pending_approval",
                "suggestion": "Record the next meal; contact a veterinarian if concerned.",
                "tool_result": None}
            if key is not None:
                self.keys[key] = rid
            self._event(rid, "created", owner)
            return self._snapshot(rid)

    def _pending_owned(self, rid, actor):
        item = self.requests.get(rid)
        if item is None:
            raise ValidationError("unknown request")
        if not isinstance(actor, str) or actor != item['owner']:
            raise ValidationError("actor is not owner (synthetic check only)")
        if item['state'] != 'pending_approval':
            raise ValidationError("request is not pending")
        return item

    def approve(self, rid, actor):
        with self.lock:
            item = self._pending_owned(rid, actor)
            # This mock tool never changes external systems. Failure is fail-closed.
            try:
                result = self.tool.execute(rid, item['pet'])
            except Exception:
                item['state'] = 'tool_failed'
                self._event(rid, 'tool_failed', actor)
                return self._snapshot(rid)
            if result.get('external_effect') is not False:
                item['state'] = 'tool_failed'
                self._event(rid, 'unsafe_tool_result_blocked', actor)
                return self._snapshot(rid)
            item['tool_result'] = result
            item['state'] = 'completed'
            self._event(rid, 'approved_and_simulated', actor)
            return self._snapshot(rid)

    def reject(self, rid, actor):
        with self.lock:
            item = self._pending_owned(rid, actor)
            item['state'] = 'rejected'
            self._event(rid, 'rejected', actor)
            return self._snapshot(rid)

    def verify_chain(self):
        with self.lock:
            prev = '0' * 64
            for expected, event in enumerate(self.events, 1):
                payload = {k:v for k,v in event.items() if k != 'hash'}
                if event['seq'] != expected or event['prev_hash'] != prev:
                    return False
                digest = hashlib.sha256(json.dumps(payload, sort_keys=True,
                         separators=(",", ":")).encode()).hexdigest()
                if digest != event.get('hash'):
                    return False
                prev = digest
            return prev == self.head
