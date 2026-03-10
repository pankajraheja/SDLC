"""
Architecture Agent

Converts product requirements into a practical technical architecture for a
starter application. Calls the LLM through the provider abstraction and
validates the response against the ArchitectureOutput contract.
"""

from __future__ import annotations

import json

from pydantic import ValidationError

from backend.agents.base import BaseAgent
from backend.contracts import (
    ArchitectureOutput,
    ProjectRequest,
    RequirementsOutput,
)

SYSTEM_PROMPT = (
    "You are a senior software architect. Your job is to take a set of product "
    "requirements and design a simple, practical architecture for a starter "
    "application that a developer can actually build.\n\n"
    "Rules:\n"
    "- Keep the design simple. This is a starter project, not an enterprise system.\n"
    "- Do NOT overengineer. Avoid microservices, message queues, or complex infra "
    "unless the requirements explicitly demand them.\n"
    "- Respond with ONLY valid JSON. No markdown, no code fences, no commentary.\n"
    "- The JSON object must contain exactly these keys:\n"
    '  "stack"             – a dict mapping role to technology '
    '(e.g. {"frontend": "react", "backend": "fastapi", "database": "sqlite"})\n'
    '  "folder_structure"  – a dict mapping folder paths to short descriptions '
    '(e.g. {"src/api": "API route handlers"})\n'
    '  "components"        – a list of component/module name strings\n'
    '  "api_endpoints"     – a list of dicts, each with "method", "path", '
    'and "description"\n'
    '  "data_models"       – a list of dicts, each with "name" and "fields" '
    "(fields is a dict of field name to type)\n"
    "- Keep lists concise (3–10 items each).\n"
    "- Only include technologies mentioned or implied by the requirements.\n"
)


class ArchitectureAgent(BaseAgent):
    """Designs a practical starter architecture from project requirements."""

    async def run(
        self,
        request: ProjectRequest,
        requirements: RequirementsOutput,
    ) -> ArchitectureOutput:
        """Call the LLM and return a validated ArchitectureOutput."""
        user_prompt = (
            f"Project name: {request.project_name}\n"
            f"Description: {request.description}\n"
            f"Target stack: {request.target_stack}\n"
            f"Constraints: {', '.join(request.constraints) if request.constraints else 'None'}\n"
            f"\n"
            f"Requirements:\n"
            f"  Summary: {requirements.summary}\n"
            f"  User stories:\n"
            + "".join(f"    - {s}\n" for s in requirements.user_stories)
            + f"  Acceptance criteria:\n"
            + "".join(f"    - {c}\n" for c in requirements.acceptance_criteria)
            + f"  Constraints:\n"
            + "".join(f"    - {c}\n" for c in requirements.constraints)
        )

        raw = await self._provider.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        data = self._parse_json(raw)

        try:
            return ArchitectureOutput(**data)
        except ValidationError as exc:
            raise ValueError(
                f"LLM output failed ArchitectureOutput validation: {exc}"
            ) from exc
