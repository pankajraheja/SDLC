"""
Test harness for the Requirements Agent.

Run from the project root:
    python -m backend.scripts.test_requirements_agent
"""

from __future__ import annotations

import asyncio
import json
import sys


def main() -> None:
    # Ensure env vars are loaded before any other backend imports
    from dotenv import load_dotenv

    load_dotenv()

    from backend.contracts import ProjectRequest
    from backend.agents.requirements_agent import RequirementsAgent

    request = ProjectRequest(
        project_name="task tracker",
        description=(
            "Build a simple task tracker with login, dashboard, and CRUD for tasks."
        ),
        target_stack="react + fastapi",
        constraints=[
            "simple starter project",
            "clean folder structure",
            "easy to run locally",
        ],
    )

    print("=" * 60)
    print("  Requirements Agent – Test Harness")
    print("=" * 60)
    print()
    print("REQUEST:")
    print(json.dumps(request.model_dump(), indent=2))
    print()

    agent = RequirementsAgent()

    try:
        result = asyncio.run(agent.run(request))
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}")
        sys.exit(1)

    print("REQUIREMENTS OUTPUT:")
    print(json.dumps(result.model_dump(), indent=2))


if __name__ == "__main__":
    main()
