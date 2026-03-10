"""
Requirements Agent

Converts a ProjectRequest into structured software requirements by calling
the LLM through the provider abstraction and validating the response against
the RequirementsOutput contract.
"""

from __future__ import annotations

from pydantic import ValidationError

from backend.agents.base import BaseAgent
from backend.contracts import ProjectRequest, RequirementsOutput

SYSTEM_PROMPT = (
    "You are a senior product analyst. Your job is to take a project brief "
    "and produce a structured requirements document.\n\n"
    "Rules:\n"
    "- Respond with ONLY valid JSON. No markdown, no code fences, no commentary.\n"
    "- The JSON object must contain exactly these keys:\n"
    '  "summary"             – a concise paragraph describing the project\n'
    '  "user_stories"        – a list of user-story strings (As a … I want … So that …)\n'
    '  "acceptance_criteria"  – a list of testable acceptance-criteria strings\n'
    '  "constraints"         – a list of technical or business constraints\n'
    "- Keep each list between 3 and 10 items.\n"
    "- Do not invent technologies or features not implied by the brief.\n"
)


class RequirementsAgent(BaseAgent):
    """Generates structured requirements from a project request."""

    async def run(self, request: ProjectRequest) -> RequirementsOutput:
        """Call the LLM and return a validated RequirementsOutput."""
        user_prompt = (
            f"Project name: {request.project_name}\n"
            f"Description: {request.description}\n"
            f"Target stack: {request.target_stack}\n"
            f"Constraints: {', '.join(request.constraints) if request.constraints else 'None'}\n"
        )

        raw = await self._provider.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        data = self._parse_json(raw)

        try:
            return RequirementsOutput(**data)
        except ValidationError as exc:
            raise ValueError(
                f"LLM output failed RequirementsOutput validation: {exc}"
            ) from exc
