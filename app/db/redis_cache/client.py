import os
from redis.asyncio import Redis
from dotenv import load_dotenv

load_dotenv()

ENV = os.getenv("ENV", "development")

redis_env: dict = {}

redis_client = None

if ENV == "production":
    # Initialize Redis client
    redis_client = Redis(
        host=os.getenv("REDIS_HOST"),
        port=os.getenv("REDIS_PORT"),
        password=os.getenv("REDIS_PASSWORD") ,
        decode_responses=True,
    )
else:
    redis_client = Redis(
        host=os.getenv("REDIS_HOST"),
        port=os.getenv("REDIS_PORT"),
        password=os.getenv("REDIS_PASSWORD") ,
        decode_responses=True,
    )


async def test_redis():
    try:
        pong = await redis_client.ping()
        print(f"[REDIS] ERROR: test_redis Connected successfully! PONG={pong}")
        return True
    except Exception as e:
        print(f"[REDIS] ERROR: test_redis Connection failed: {e}")
        return False
