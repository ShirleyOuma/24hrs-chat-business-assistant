# ai/memory.py

from collections import defaultdict
from typing import List

MAX_TURNS = 5  # keep last N messages per session

SESSION_MEMORY: dict[str, List[str]] = defaultdict(list)

SESSION_MEMORY = defaultdict(list)
SESSION_SLOT_PROGRESS = defaultdict(dict)
SESSION_ACTIVE_INTENT = defaultdict(lambda: {"intent": None, "step": 0, "slots": {}})


def add_to_memory(session_id: str, message: str):
    SESSION_MEMORY[session_id].append(message)

    # Trim memory to last N messages
    if len(SESSION_MEMORY[session_id]) > MAX_TURNS:
        SESSION_MEMORY[session_id] = SESSION_MEMORY[session_id][-MAX_TURNS:]


def get_memory(session_id: str) -> List[str]:
    return SESSION_MEMORY.get(session_id, [])


def clear_memory(session_id: str):
    SESSION_MEMORY.pop(session_id, None)
