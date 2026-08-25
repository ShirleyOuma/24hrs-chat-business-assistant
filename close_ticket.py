import asyncio
from app.db.sessions import get_db
from sqlalchemy import text

async def close_tickets():
    db_gen = get_db()
    db = await anext(db_gen)
    await db.execute(text("UPDATE tickets SET status='closed' WHERE status='open'"))
    await db.commit()
    print("Done - all open tickets closed")

asyncio.run(close_tickets())