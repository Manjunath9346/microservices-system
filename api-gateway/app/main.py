from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes import router
from .nats_client import nats_client


app = FastAPI(title="API Gateway")


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API routes
app.include_router(router)


# NATS connection
@app.on_event("startup")
async def startup():
    await nats_client.connect()
    print("✅ Gateway connected to NATS")


# Health check
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "api-gateway"
    }


# Run with:
# uvicorn app.main:app --host 127.0.0.1 --port 8000