async def acquire_ticket_lock(ticket_id: str, agent_id: str) -> bool:
    key = f"ticket:lock:{ticket_id}"
    return await redis.set(key, agent_id, nx=True, ex=300)

async def release_ticket_lock(ticket_id: str):
    await redis.delete(f"ticket:lock:{ticket_id}")
