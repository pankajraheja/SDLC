"""
Run Storage

Persists and retrieves pipeline run state. Starts as in-memory storage;
can be swapped for a database later.
"""

from __future__ import annotations

from backend.contracts import SDLCState

_runs: dict[str, SDLCState] = {}


def save_run(run_id: str, state: SDLCState) -> None:
    """Save or update a pipeline run."""
    _runs[run_id] = state


def get_run(run_id: str) -> SDLCState | None:
    """Retrieve a pipeline run by ID, or None if not found."""
    return _runs.get(run_id)


def list_runs() -> list[str]:
    """Return all stored run IDs."""
    return list(_runs.keys())
