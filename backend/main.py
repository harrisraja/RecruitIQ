import os
import secrets
import re
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import ROOT, setup, visitor
from routes import router


@asynccontextmanager
async def lifespan(app):
    load_dotenv(ROOT / ".env")
    setup()
    yield


app = FastAPI(title="RecruitIQ", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type"],
)
app.include_router(router, prefix="/api")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/api/session")
def session():
    return {"ok": True}


if os.getenv("RECRUIT_DEMO") == "1":
    @app.middleware("http")
    async def isolate(request, call_next):
        if not request.url.path.startswith("/api/"):
            return await call_next(request)
        key = request.cookies.get("__Host-recruit", "")
        first = not re.fullmatch("[0-9a-f]{64}", key)
        if first:
            if request.url.path != "/api/session" or request.method != "POST":
                return JSONResponse({"detail": "Refresh to start a session."}, 401)
            key = secrets.token_hex(32)
        if request.method in {"POST", "PATCH"}:
            size = request.headers.get("content-length", "")
            if not size.isdecimal() or len(size) > 8 or int(size) > 5100000:
                return JSONResponse({"detail": "Request too large."}, 413)
        token = visitor.set(key)
        try:
            response = await call_next(request)
        finally:
            visitor.reset(token)
        if first:
            response.set_cookie("__Host-recruit", key, secure=True,
                                httponly=True, samesite="lax")
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["Vary"] = "Cookie"
        return response

    app.mount("/", StaticFiles(directory=ROOT.parent / "frontend" / "dist", html=True))
