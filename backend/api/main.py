"""
API Entrypoint

Exposes the agentic SDLC pipeline over HTTP. All agent, prompt, and provider
logic lives in the agents/ and providers/ packages — this file is a thin
request-handling layer.
"""

from __future__ import annotations

import traceback

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.config import APP_NAME
from backend.contracts import ProjectRequest, SDLCState
from backend.services.orchestrator import SDLCPipelineOrchestrator

app = FastAPI(title=APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy-initialised so the app can start even when LLM_API_KEY is not yet set
# (e.g. health checks, container readiness probes).
_orchestrator: SDLCPipelineOrchestrator | None = None


def _get_orchestrator() -> SDLCPipelineOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = SDLCPipelineOrchestrator()
    return _orchestrator


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/pipeline/run", response_model=SDLCState)
async def run_pipeline(request: ProjectRequest) -> SDLCState:
    """Run the full SDLC pipeline for a project request."""
    try:
        state = await _get_orchestrator().run_pipeline(request)
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Pipeline failed: {exc}",
        ) from exc
    return state
