"""
Review Agent

Reviews generated code and test files against the original requirements.
Scores quality, identifies issues, and decides whether to approve or reject
the output for another iteration.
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
    ReviewOutput,
    TestOutput,
)

SYSTEM_PROMPT = (
    "You are a senior code reviewer. Your job is to review generated application "
    "code and tests against the original requirements and architecture.\n\n"
    "Rules:\n"
    "- Evaluate whether the code fulfils the requirements and follows the architecture.\n"
    "- Check that tests are meaningful and cover key functionality.\n"
    "- Be pragmatic — this is a v1 starter project, not production software.\n"
    "- Approve if the code is reasonable, functional, and consistent.\n"
    "- Reject only if there are clear, fixable problems.\n"
    "- Respond with ONLY valid JSON. No markdown, no code fences, no commentary.\n"
    "- The JSON object must contain exactly these keys:\n"
    '  "approved"        – boolean, true if the code is acceptable\n'
    '  "score"           – integer 1-10, overall quality score\n'
    '  "issues"          – list of objects with "severity" and "description"\n'
    '  "suggested_fixes" – list of short fix-description strings\n'
    "- If approved, issues and suggested_fixes can be empty lists.\n"
    "- Keep issues concise and actionable.\n"
)


class ReviewAgent(BaseAgent):
    """Reviews generated code and tests, scores quality, approves or rejects."""

    async def run(
        self,
        request: ProjectRequest,
        requirements: RequirementsOutput,
        architecture: ArchitectureOutput,
        codegen: CodegenOutput,
        testing: TestOutput,
    ) -> ReviewOutput:
        """Call the LLM and return a validated ReviewOutput."""
        code_listing = "\n".join(
            f"--- {path} ---\n{content}"
            for path, content in codegen.files.items()
        )
        test_listing = "\n".join(
            f"--- {path} ---\n{content}"
            for path, content in testing.test_files.items()
        )

        user_prompt = (
            f"Project name: {request.project_name}\n"
            f"Description: {request.description}\n"
            f"Target stack: {request.target_stack}\n"
            f"\n"
            f"Requirements summary: {requirements.summary}\n"
            f"Acceptance criteria:\n"
            + "".join(f"  - {c}\n" for c in requirements.acceptance_criteria)
            + f"\n"
            f"Architecture stack: {json.dumps(architecture.stack)}\n"
            f"API endpoints: {json.dumps(architecture.api_endpoints)}\n"
            f"\n"
            f"Generated source files:\n{code_listing}\n"
            f"\n"
            f"Generated test files:\n{test_listing}\n"
        )

        raw = await self._provider.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        data = self._parse_json(raw)

        try:
            return ReviewOutput(**data)
        except ValidationError as exc:
            raise ValueError(
                f"LLM output failed ReviewOutput validation: {exc}"
            ) from exc
