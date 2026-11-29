# Autonomous Multi-Agent Enterprise Resolution System

A stateful multi-agent orchestration system built with **LangGraph**, **FastAPI**, **ChromaDB**, and **Pydantic**. Designed to triage enterprise support queries, retrieve standard operating procedures (SOPs) via RAG, and execute external REST API actions with **Human-in-the-Loop (HITL)** safety guardrails.

## Architecture Overview

```text
[User Query] ──> [Router Agent (Pydantic)]
                       │
          ┌────────────┴────────────┐
          ▼                         ▼
 [Researcher Agent]        [Action-Execution Agent]
 (ChromaDB SOP RAG)        (Tool Calling + HITL Interrupt)
          │                         │
          └────────────┬────────────┘
                       ▼
               [Responder Agent]
                       │
                       ▼
              [Structured Summary]
```

## Key Features
- **Stateful Multi-Agent Orchestration:** Uses LangGraph `StateGraph` with `MemorySaver` checkpointing for persistent execution state across interrupts.
- **Structured Routing & Guardrails:** Enforces deterministic intent classification (`research_only` vs. `execute_action`) and risk assessment (`low` vs. `high`) via Pydantic schemas.
- **RAG Knowledge Retrieval:** Integrates ChromaDB vector search to ground responses in enterprise runbooks and SOPs.
- **Human-in-the-Loop (HITL) Checkpoints:** Pauses high-risk tool executions using LangGraph `interrupt()` and resumes safely via `/approve` endpoint.

## Quickstart

```bash
# 1. Clone the repository
git clone [https://github.com/Gitcoding7/multi-agent-enterprise-resolver.git](https://github.com/Gitcoding7/multi-agent-enterprise-resolver.git)
cd multi-agent-enterprise-resolver

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env

# 4. Start the FastAPI server
uvicorn app.main:app --reload
```

## API Endpoints
- `POST /resolve` — Submits a support ticket (`ticket_id`, `query`) into the LangGraph workflow.
- `POST /approve` — Resumes an interrupted high-risk workflow with human approval (`ticket_id`, `approved`).
