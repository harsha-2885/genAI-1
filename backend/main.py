import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes import agents, deals, chat

app = FastAPI(
    title="The Price Is Right API",
    description="Backend API for the AI-powered bargain finder.",
    version="1.0.0"
)

frontend_origin = os.getenv("FRONTEND_ORIGIN", "").rstrip("/")

allowed_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

if frontend_origin:
    allowed_origins.append(frontend_origin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(agents.router, prefix="/api/agents", tags=["Agents"])
app.include_router(deals.router, prefix="/api/deals", tags=["Deals"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])

@app.get("/")
def home():
    return {
        "message": "Welcome to The Price Is Right API",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
