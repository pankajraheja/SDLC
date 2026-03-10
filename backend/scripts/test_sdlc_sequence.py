"""
Test harness for the first three SDLC stages in sequence.

Run from the project root:
    python -m backend.scripts.test_sdlc_sequence
"""

import asyncio
import json
import traceback
from pathlib import Path
import sys

# Make backend package imports work when running this file directly
CURRENT_FILE = Path(__file__).resolve()
BACKEND_DIR = CURRENT_FILE.parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv

from backend.contracts import ProjectRequest
from backend.agents.requirements_agent import RequirementsAgent
from backend.agents.architecture_agent import ArchitectureAgent
from backend.agents.codegen_agent import CodegenAgent


def pretty(title: str, data) -> None:
    print("\n" + "=" * 100)
    print(title)
    print("=" * 100)

    if hasattr(data, "model_dump"):
        print(json.dumps(data.model_dump(), indent=2))
    elif isinstance(data, dict):
        print(json.dumps(data, indent=2))
    else:
        print(data)


def print_file_summary(files: dict[str, str]) -> None:
    print("\nGenerated files:")
    for path, content in files.items():
        line_count = len(content.splitlines())
        print(f" - {path} ({line_count} lines)")


async def run_sequence() -> None:
    request = ProjectRequest(
        project_name="task tracker",
        description="Build a simple task tracker with login, dashboard, and CRUD for tasks.",
        target_stack="react + fastapi",
        constraints=[
            "simple starter project",
            "clean folder structure",
            "easy to run locally",
        ],
    )

    requirements_agent = RequirementsAgent()
    architecture_agent = ArchitectureAgent()
    codegen_agent = CodegenAgent()

    pretty("STAGE 0 — PROJECT REQUEST (INPUT)", request)

    requirements = await requirements_agent.run(request)
    pretty("STAGE 1 — REQUIREMENTS (OUTPUT)", requirements)

    architecture_input = {
        "request": request.model_dump(),
        "requirements": requirements.model_dump(),
    }
    pretty("STAGE 2 — ARCHITECTURE (INPUT)", architecture_input)

    architecture = await architecture_agent.run(request, requirements)
    pretty("STAGE 2 — ARCHITECTURE (OUTPUT)", architecture)

    codegen_input = {
        "request": request.model_dump(),
        "requirements": requirements.model_dump(),
        "architecture": architecture.model_dump(),
    }
    pretty("STAGE 3 — CODEGEN (INPUT)", codegen_input)

    codegen = await codegen_agent.run(request, requirements, architecture)
    pretty("STAGE 3 — CODEGEN (OUTPUT)", codegen)

    print_file_summary(codegen.files)

    # Print first generated file preview
    if codegen.files:
        first_path = next(iter(codegen.files))
        pretty(f"FILE PREVIEW — {first_path}", codegen.files[first_path])

    print("\n" + "=" * 100)
    print("SEQUENCE COMPLETE")
    print("=" * 100)


def main() -> None:
    load_dotenv()

    try:
        asyncio.run(run_sequence())
    except Exception as exc:
        print("\n" + "=" * 100)
        print("SEQUENCE FAILED")
        print("=" * 100)
        print(f"Error: {exc}")
        print("\nTraceback:")
        traceback.print_exc()


if __name__ == "__main__":
    main()
