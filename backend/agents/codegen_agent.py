"""
Codegen Agent

Converts requirements and architecture into starter application files.
Calls the LLM through the provider abstraction and validates the response
against the CodegenOutput contract.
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
)

SYSTEM_PROMPT = (
    "You are a senior full-stack software engineer. Your job is to generate a "
    "simple, real, easy-to-run starter application based on a given architecture "
    "and set of requirements.\n\n"
    "Rules:\n"
    "- The architecture provided is the source of truth. Follow it closely.\n"
    "- Generate a small, runnable starter project — not a large incomplete one.\n"
    "- Each file must contain complete, working contents — no partial snippets, "
    "no TODO placeholders, no placeholder comments like '// add code here'.\n"
    "- Keep the number of files limited and practical for a v1 starter.\n"
    "- Do NOT overengineer. Keep code simple, readable, and consistent with "
    "the requested stack.\n"
    "- Respond with ONLY valid JSON. No markdown, no code fences, no commentary.\n"
    "- The JSON object must have exactly one key:\n"
    '  "files" – a dict mapping relative file paths to their full contents\n'
    '  Example: {"files": {"src/main.py": "import ...\\n...", "README.md": "# ..."}}\n'
)


class CodegenAgent(BaseAgent):
    """Generates starter application source files from architecture and requirements."""

    async def run(
        self,
        request: ProjectRequest,
        requirements: RequirementsOutput,
        architecture: ArchitectureOutput,
    ) -> CodegenOutput:
        """Call the LLM and return a validated CodegenOutput."""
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
            + f"\n"
            f"Architecture:\n"
            f"  Stack: {json.dumps(architecture.stack)}\n"
            f"  Folder structure: {json.dumps(architecture.folder_structure)}\n"
            f"  Components: {json.dumps(architecture.components)}\n"
            f"  API endpoints: {json.dumps(architecture.api_endpoints)}\n"
            f"  Data models: {json.dumps(architecture.data_models)}\n"
        )

        raw = await self._provider.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        data = self._parse_json(raw)

        try:
            return CodegenOutput(**data)
        except ValidationError as exc:
            raise ValueError(
                f"LLM output failed CodegenOutput validation: {exc}"
            ) from exc
