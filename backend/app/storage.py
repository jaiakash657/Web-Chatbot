# app/storage.py
from collections import defaultdict
import time

class Storage:
    def __init__(self):
        # simple in-memory store: {call_id: [messages]}
        self.store = defaultdict(list)
        self.meta = {}

    def create_call(self, call_id):
        self.store[call_id] = []
        self.meta[call_id] = {"started_at": time.time(), "ended_at": None}

    def append_transcript(self, call_id, msg):
        self.store[call_id].append(msg)

    def get_transcript(self, call_id):
        msgs = self.store.get(call_id)
        if msgs is None:
            return None
        # return plain concatenated transcript for summary endpoint
        return "\n".join([f"{m.get('from')}: {m.get('text')}" for m in msgs])

    def set_ended(self, call_id):
        self.meta[call_id]["ended_at"] = time.time()

    def get_duration(self, call_id):
        meta = self.meta.get(call_id)
        if not meta:
            return 0
        if meta["ended_at"] is None:
            return int(time.time() - meta["started_at"])
        return int(meta["ended_at"] - meta["started_at"])
