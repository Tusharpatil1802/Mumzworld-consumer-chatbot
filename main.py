# main.py — FastAPI entry point
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from contextlib import asynccontextmanager
import uvicorn
import os

from config import get_settings
from database import connect_db, disconnect_db, get_db
from routes.chat import router as chat_router

settings = get_settings()


# ── LIFESPAN (startup / shutdown) ─────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_db()
    print(f"🚀 Server running on http://localhost:{settings.port}")
    print(f"📦 Using model: {settings.llm_model}")
    yield
    # Shutdown
    await disconnect_db()


# ── APP ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="Mumzworld Customer Chatbot",
    description="AI-powered customer assistant for Mumzworld",
    version="1.0.0",
    lifespan=lifespan
)

# CORS — allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── ROUTES ────────────────────────────────────────────────────────────
app.include_router(chat_router)


# ── HEALTH CHECK ──────────────────────────────────────────────────────
@app.get("/api/health")
async def health():
    db = get_db()
    db_status = "connected" if db is not None else "disconnected"
    return JSONResponse({"status": "ok", "db": db_status})


# ── SERVE FRONTEND ────────────────────────────────────────────────────
frontend_path = os.path.join(os.path.dirname(__file__), "frontend")

if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_frontend():
        index_path = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        return JSONResponse({"message": "Frontend not found. API is running."})

    # Catch-all for SPA routing
    @app.get("/{full_path:path}", include_in_schema=False)
    async def catch_all(full_path: str):
        # Don't intercept API routes
        if full_path.startswith("api/"):
            return JSONResponse({"error": "Not found"}, status_code=404)
        index_path = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        return JSONResponse({"error": "Not found"}, status_code=404)


# ── RUN ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=True,
        reload_dirs=["."]
    )
