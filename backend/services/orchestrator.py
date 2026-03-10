"""
Orchestrator

Coordinates the SDLC stages for one project request. Runs agents in sequence,
stores outputs in SDLCState, and handles the review-retry loop.
"""

from __future__ import annotations

from backend.contracts import ProjectRequest, SDLCState
from backend.workflow import MAX_REVIEW_RETRIES, Stage

from backend.agents.requirements_agent import RequirementsAgent
from backend.agents.architecture_agent import ArchitectureAgent
from backend.agents.codegen_agent import CodegenAgent
from backend.agents.testing_agent import TestingAgent
from backend.agents.review_agent import ReviewAgent


class SDLCPipelineOrchestrator:
    """Runs the full SDLC pipeline for a single project request."""

    def __init__(self) -> None:
        self._requirements_agent = RequirementsAgent()
        self._architecture_agent = ArchitectureAgent()
        self._codegen_agent = CodegenAgent()
        self._testing_agent = TestingAgent()
        self._review_agent = ReviewAgent()

    async def run_pipeline(self, request: ProjectRequest) -> SDLCState:
        """Execute the SDLC pipeline and return the final state."""
        state = SDLCState(
            request=request,
            current_stage=Stage.REQUIREMENTS,
        )

        # ── Stage 1: Requirements ───────────────────────────────────────
        state.current_stage = Stage.REQUIREMENTS
        state.requirements = await self._requirements_agent.run(request)

        # ── Stage 2: Architecture ───────────────────────────────────────
        state.current_stage = Stage.ARCHITECTURE
        state.architecture = await self._architecture_agent.run(
            request, state.requirements
        )

        # ── Stages 3-5: Codegen → Testing → Review (with retry loop) ───
        state = await self._run_codegen_review_loop(state)

        return state

    async def _run_codegen_review_loop(self, state: SDLCState) -> SDLCState:
        """Run codegen → testing → review, retrying on rejection.

        Retries are capped at MAX_REVIEW_RETRIES. The loop exits early if the
        review agent approves. If all retries are exhausted the pipeline returns
        the last attempt so the caller can decide what to do.
        """
        for attempt in range(1, MAX_REVIEW_RETRIES + 2):  # 1 initial + retries
            # ── Codegen ─────────────────────────────────────────────────
            state.current_stage = Stage.CODEGEN
            state.codegen = await self._codegen_agent.run(
                state.request, state.requirements, state.architecture
            )

            # ── Testing ─────────────────────────────────────────────────
            state.current_stage = Stage.TESTING
            state.testing = await self._testing_agent.run(
                state.request,
                state.requirements,
                state.architecture,
                state.codegen,
            )

            # ── Review ──────────────────────────────────────────────────
            state.current_stage = Stage.REVIEW
            state.review = await self._review_agent.run(
                state.request,
                state.requirements,
                state.architecture,
                state.codegen,
                state.testing,
            )

            if state.review.approved:
                break

            # Not approved — check if we have retries left
            if attempt <= MAX_REVIEW_RETRIES:
                state.iteration_count += 1
            # else: final attempt exhausted, exit with last state

        return state
