# Agentic SDLC

An AI-powered software development lifecycle pipeline that generates applications step by step using autonomous agents.

## Overview

Each stage of the SDLC is handled by a dedicated agent with a single responsibility. A project request enters the pipeline and flows through requirements gathering, architecture design, code generation, testing, review, and packaging — producing a complete application as output.

## Pipeline Stages

| Stage | Agent | Description |
|-------|-------|-------------|
| **Requirements** | Requirements Agent | Expands a project request into user stories and acceptance criteria |
| **Architecture** | Architecture Agent | Designs the tech stack, folder layout, and API surface |
| **Codegen** | Codegen Agent | Generates source files implementing the architecture |
| **Testing** | Testing Agent | Generates test files for the produced code |
| **Review** | Review Agent | Scores quality, approves or rejects the output |
| **Package** | Packaging (deterministic) | Bundles approved artifacts for download |

If the review agent rejects, the pipeline retries the codegen → testing → review loop (max 2 retries in v1).

## Project Structure

```
SDLC/
├── backend/
│   ├── api/
│   │   └── main.py              # FastAPI app (/health, /pipeline/run)
│   ├── agents/
│   │   ├── base.py              # BaseAgent with LLM provider + JSON parsing
│   │   ├── requirements_agent.py  # Stage 1: user stories & acceptance criteria
│   │   ├── architecture_agent.py  # Stage 2: stack, folders, endpoints
│   │   ├── codegen_agent.py       # Stage 3: generate source files
│   │   ├── testing_agent.py       # Stage 4: generate test files
│   │   └── review_agent.py        # Stage 5: score, approve/reject
│   ├── providers/
│   │   ├── base.py              # Abstract LLMProvider interface
│   │   ├── openai_provider.py   # OpenAI chat completions provider
│   │   └── factory.py           # Provider instantiation by config
│   ├── scripts/
│   │   ├── test_requirements_agent.py   # Single-agent test harness
│   │   └── test_sdlc_sequence.py        # Multi-stage sequence runner
│   ├── services/
│   │   ├── orchestrator.py      # Pipeline execution and retry loop
│   │   └── packaging.py         # Deterministic artifact bundling
│   ├── storage/
│   │   └── runs.py              # In-memory run state persistence
│   ├── output/                  # Generated project artifacts
│   ├── contracts.py             # Pydantic models for stage inputs/outputs
│   ├── workflow.py              # Stage definitions, order, and retry policy
│   ├── config.py                # App settings from environment variables
│   ├── requirements.txt         # Python dependencies
│   └── .env.example             # Example environment variables
└── README.md
```

## Getting Started

```bash
cd SDLC
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env   # then add your OpenAI API key
```

**Run the API server:**
```bash
uvicorn backend.api.main:app --reload
```

**Test a single agent:**
```bash
python -m backend.scripts.test_requirements_agent
```

**Run the full pipeline sequence:**
```bash
python -m backend.scripts.test_sdlc_sequence
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/pipeline/run` | Run the full SDLC pipeline (accepts `ProjectRequest` body) |

## Status

**v1 — Foundation phase**

- [x] Pipeline contracts (Pydantic models)
- [x] Workflow definition (stages, order, retry policy)
- [x] Backend skeleton (agents, providers, services, storage, API)
- [x] LLM provider abstraction (OpenAI)
- [x] Requirements Agent
- [x] Architecture Agent
- [x] Codegen Agent
- [x] Testing Agent
- [x] Review Agent
- [x] Orchestrator with review-retry loop
- [x] FastAPI endpoints (`/health`, `/pipeline/run`)
- [x] Test scripts (single agent + full sequence)
- [x] Frontend (React single-page app)
- [ ] Packaging service (zip artifacts)
- [ ] Run persistence (save/load pipeline state)
- [ ] Additional providers (Anthropic, Groq, Ollama)
