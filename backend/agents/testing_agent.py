"""
Testing Agent

Generates starter test files for the generated application code. Uses the
produced source files as the primary source of truth, with requirements and
architecture for additional context.
"""

from __future__ import annotations

import json

from pydantic import ValidationError

from backend.agents.base import BaseAgent
from backend.contracts import (
    ArchitectureOutput,
    CodegenOutput,
    ProjectRequest,
    RequirementsOutput,
    TestOutput,
)

SYSTEM_PROMPT = (
    "You are a practical QA engineer. Your job is to generate a small, realistic "
    "set of starter tests for a generated application.\n\n"
    "Rules:\n"
    "- Use the generated source code as the primary source of truth.\n"
    "- Also use the requirements and architecture for context.\n"
    "- Focus on high-value tests: happy path, basic edge cases, and obvious "
    "failure scenarios.\n"
    "- Keep the number of test files limited and practical for a v1 starter.\n"
    "- Generate complete test files with real assertions — no partial snippets, "
    "no TODO placeholders.\n"
    "- Use the testing conventions that match the target stack (e.g. pytest for "
    "Python, vitest/jest for React/JS).\n"
    "- Do NOT overengineer. Skip e2e, browser, or integration tests for now.\n"
    "- Respond with ONLY valid JSON. No markdown, no code fences, no commentary.\n"
    "- The JSON object must have exactly one key:\n"
    '  "test_files" – a dict mapping relative file paths to their full contents\n'
    '  Example: {"test_files": {"tests/test_main.py": "import pytest\\n..."}}\n'
)


class TestingAgent(BaseAgent):
    """Generates starter test files for the produced application code."""

    async def run(
        self,
        request: ProjectRequest,
        requirements: RequirementsOutput,
        architecture: ArchitectureOutput,
        codegen: CodegenOutput,
    ) -> TestOutput:
        """Call the LLM and return a validated TestOutput."""
        # Build a compact representation of generated files
        file_listing = "\n".join(
            f"--- {path} ---\n{content}"
            for path, content in codegen.files.items()
        )

        user_prompt = (
            f"Project name: {request.project_name}\n"
            f"Description: {request.description}\n"
            f"Target stack: {request.target_stack}\n"
            f"Constraints: {', '.join(request.constraints) if request.constraints else 'None'}\n"
            f"\n"
            f"Requirements:\n"
            f"  Summary: {requirements.summary}\n"
            f"  Acceptance criteria:\n"
            + "".join(f"    - {c}\n" for c in requirements.acceptance_criteria)
            + f"\n"
            f"Architecture:\n"
            f"  Stack: {json.dumps(architecture.stack)}\n"
            f"  API endpoints: {json.dumps(architecture.api_endpoints)}\n"
            f"  Data models: {json.dumps(architecture.data_models)}\n"
            f"\n"
            f"Generated source files:\n{file_listing}\n"
        )

        raw = await self._provider.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        data = self._parse_json(raw)

        try:
            return TestOutput(**data)
        except ValidationError as exc:
            raise ValueError(
                f"LLM output failed TestOutput validation: {exc}"
            ) from exc
