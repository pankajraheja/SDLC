"""
SDLC Workflow Definition

Source-of-truth for pipeline stage order, agent roles, and retry policy.
No business logic or LLM calls — purely declarative configuration that the
orchestrator will consume.

Why stages are separated:
    Each stage maps to a single responsibility. This keeps agents focused,
    makes outputs testable in isolation, and lets us swap implementations
    (e.g. replace an LLM stage with a deterministic one) without touching
    the rest of the pipeline.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


# ── Pipeline stages ─────────────────────────────────────────────────────────

class Stage(StrEnum):
    """Canonical names for every SDLC pipeline stage."""

    REQUIREMENTS = "requirements"
    ARCHITECTURE = "architecture"
    CODEGEN = "codegen"
    TESTING = "testing"
    REVIEW = "review"
    PACKAGE = "package"


# ── Stage metadata ──────────────────────────────────────────────────────────

@dataclass(frozen=True)
class StageDefinition:
    """Describes a single pipeline stage for orchestration planning."""

    name: str
    description: str
    input_models: list[str] = field(default_factory=list)
    output_model: str = ""
    is_llm_stage: bool = True


STAGE_DEFINITIONS: dict[Stage, StageDefinition] = {
    Stage.REQUIREMENTS: StageDefinition(
        name="Requirements Agent",
        description="Expands a project request into user stories and acceptance criteria.",
        input_models=["ProjectRequest"],
        output_model="RequirementsOutput",
    ),
    Stage.ARCHITECTURE: StageDefinition(
        name="Architecture Agent",
        description="Designs the technical stack, folder layout, and API surface.",
        input_models=["ProjectRequest", "RequirementsOutput"],
        output_model="ArchitectureOutput",
    ),
    Stage.CODEGEN: StageDefinition(
        name="Codegen Agent",
        description="Generates source files that implement the architecture.",
        input_models=["RequirementsOutput", "ArchitectureOutput"],
        output_model="CodegenOutput",
    ),
    Stage.TESTING: StageDefinition(
        name="Testing Agent",
        description="Generates test files for the produced source code.",
        input_models=["CodegenOutput", "ArchitectureOutput"],
        output_model="TestOutput",
    ),
    Stage.REVIEW: StageDefinition(
        name="Review Agent",
        description="Reviews generated code and tests, scores quality, and approves or rejects.",
        input_models=["CodegenOutput", "TestOutput", "RequirementsOutput"],
        output_model="ReviewOutput",
    ),
    Stage.PACKAGE: StageDefinition(
        name="Packaging",
        description="Bundles approved artifacts for download. Not an LLM stage in v1 — "
        "packaging is deterministic (zip files, write manifests) so an LLM adds "
        "cost without benefit at this point.",
        input_models=["CodegenOutput", "TestOutput", "ReviewOutput"],
        output_model="PackageOutput",
        is_llm_stage=False,
    ),
}


# ── Pipeline order ──────────────────────────────────────────────────────────

PIPELINE_ORDER: list[Stage] = [
    Stage.REQUIREMENTS,
    Stage.ARCHITECTURE,
    Stage.CODEGEN,
    Stage.TESTING,
    Stage.REVIEW,
    Stage.PACKAGE,
]


# ── Retry policy (v1) ──────────────────────────────────────────────────────
#
# Retries are intentionally limited in v1:
#   - Unbounded loops risk runaway LLM costs and infinite rework cycles.
#   - Two retries is enough to catch most fixable issues while keeping
#     latency and spend predictable.
#   - Only the inner loop (codegen → testing → review) repeats; earlier
#     stages (requirements, architecture) are treated as stable once done.
#   - Packaging runs once after the review loop exits — either because the
#     review agent approved, or because MAX_REVIEW_RETRIES was exhausted
#     and we ship the best attempt.

MAX_REVIEW_RETRIES: int = 2

RETRY_STAGES: list[Stage] = [
    Stage.CODEGEN,
    Stage.TESTING,
    Stage.REVIEW,
]


def get_retry_stages() -> list[str]:
    """Return the stage names that participate in the review-retry loop."""
    return [s.value for s in RETRY_STAGES]
