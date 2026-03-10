"""
Packaging Service

Bundles approved code and test artifacts into a downloadable archive.
This is a deterministic step — no LLM involved.
"""

from __future__ import annotations

from backend.contracts import PackageOutput, SDLCState


async def package_artifacts(state: SDLCState) -> PackageOutput:
    """Create a packaged output from the completed pipeline state."""
    raise NotImplementedError("Packaging service is not yet implemented")
