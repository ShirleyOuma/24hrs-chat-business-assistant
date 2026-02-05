from collections import defaultdict, Counter
import time
import asyncio

class ConversationMemory:
    def __init__(self):
        self.user_messages = defaultdict(list)  # {user_id: [(timestamp, message, analysis)]}
        self.total_messages = 0
        self.entity_counter = Counter()
        self.active_users = set()
        self.lock = asyncio.Lock()
        self.booking_state = {}  # {user_id: {"step": int, "data": {}}}

    async def add_message(self, user_id: str, message: str, analysis: dict):
        async with self.lock:
            timestamp = time.time()
            self.user_messages[user_id].append((timestamp, message, analysis))
            self.total_messages += 1
            self.active_users.add(user_id)

            # Track entities
            for ent_text, ent_label in analysis.get("entities", []):
                self.entity_counter[ent_label] += 1

    async def get_short_term_memory(self, user_id: str, last_n: int = 10):
        return self.user_messages[user_id][-last_n:]

    async def get_analytics(self):
        return {
            "total_messages": self.total_messages,
            "active_users": len(self.active_users),
            "entity_usage": dict(self.entity_counter),
            "messages_per_user": {u: len(msgs) for u, msgs in self.user_messages.items()}
        }


    async def start_booking(self, user_id: str):
        async with self.lock:
            self.booking_state[user_id] = {"step": 1, "data": {}}

    async def update_booking(self, user_id: str, field: str, value: str):
        async with self.lock:
            if user_id not in self.booking_state:
                await self.start_booking(user_id)
            self.booking_state[user_id]["data"][field] = value
            self.booking_state[user_id]["step"] += 1

    async def get_booking_state(self, user_id: str):
        async with self.lock:
            return self.booking_state.get(user_id)

# Singleton instance
conversation_memory = ConversationMemory()