from fastapi import FastAPI
import nats
import os
from dotenv import load_dotenv

# Load environment variables BEFORE importing modules
# that use DATABASE_URL or other environment variables.
load_dotenv()

from .handlers import UserNatsHandler
from .models import Base
from .repository import engine


app = FastAPI(title="User Service")


@app.on_event("startup")
async def startup():

    # 1. Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    print("✅ Database tables ready")

    # 2. Connect to NATS
    nc = await nats.connect(
        os.getenv("NATS_URL", "nats://localhost:4222")
    )

    js = nc.jetstream()

    # 3. Create JetStream stream
    try:
        await js.add_stream(
            name="EVENTS",
            subjects=["events.user.*"],
            storage="file"
        )
        print("✅ NATS Stream 'EVENTS' ready")

    except Exception:
        print("ℹ️ Stream already exists")

    # 4. Register NATS handlers
    handler = UserNatsHandler(nc, js)
    await handler.register_subscribers()

    # 5. Store connections
    app.state.nc = nc
    app.state.js = js


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "user-service"
    }


@app.on_event("shutdown")
async def shutdown():

    if hasattr(app.state, "nc"):
        await app.state.nc.close()

    await engine.dispose()

    print("🛑 User Service stopped")