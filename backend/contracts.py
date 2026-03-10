"""
SDLC Pipeline Contracts

Source-of-truth Pydantic models for every stage of the agentic SDLC workflow.
Each model represents the input or output of a discrete pipeline stage.
"""

from __future__ import annotations

from pydantic import BaseModel


# ── Stage 1: Project intake ─────────────────────────────────────────────────

class ProjectRequest(BaseModel):
    """Initial request that kicks off the SDLC pipeline."""

    project_name: str
    description: str
    target_stack: str
    constraints: list[str] = []


# ── Stage 2: Requirements ───────────────────────────────────────────────────

class RequirementsOutput(BaseModel):
    """Structured requirements produced by the requirements-gathering agent."""

    summary: str
    user_stories: list[str]
    acceptance_criteria: list[str]
    constraints: list[str]


# ── Stage 3: Architecture ───────────────────────────────────────────────────

class ArchitectureOutput(BaseModel):
    """High-level architecture design for the project."""

    stack: dict[str, str]
    folder_structure: dict[str, str]
    components: list[str]
    api_endpoints: list[dict[str, str]]
    data_models: list[dict]


# ── Stage 4: Code generation ────────────────────────────────────────────────

class CodegenOutput(BaseModel):
    """Generated source files keyed by relative path."""

    files: dict[str, str]


# ── Stage 5: Testing ────────────────────────────────────────────────────────

class TestOutput(BaseModel):
    """Generated test files keyed by relative path."""

    test_files: dict[str, str]


# ── Stage 6: Code review ────────────────────────────────────────────────────

class ReviewIssue(BaseModel):
    """A single issue found during code review."""

    severity: str
    description: str


class ReviewOutput(BaseModel):
    """Aggregated review result with pass/fail decision."""

    approved: bool
    score: int
    issues: list[ReviewIssue]
    suggested_fixes: list[str]


# ── Stage 7: Packaging ──────────────────────────────────────────────────────

class PackageOutput(BaseModel):
    """Final packaging / deployment metadata."""

    project_id: str
    status: str
    artifacts: list[str]


# ── Full workflow state ─────────────────────────────────────────────────────

class SDLCState(BaseModel):
    """Complete state object that travels through the SDLC pipeline."""

    request: ProjectRequest
    requirements: RequirementsOutput | None = None
    architecture: ArchitectureOutput | None = None
    codegen: CodegenOutput | None = None
    testing: TestOutput | None = None
    review: ReviewOutput | None = None
    package: PackageOutput | None = None
    current_stage: str
    iteration_count: int = 0
