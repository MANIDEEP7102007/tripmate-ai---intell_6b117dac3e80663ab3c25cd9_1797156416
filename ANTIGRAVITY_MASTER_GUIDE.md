# ANTIGRAVITY_MASTER_GUIDE.md
## TripMate AI — Intelligent Multi-Agent Travel Planning and Recommendation System

> **Single source of truth for Google Antigravity.** Keep all project requirements, architecture, team instructions, WBS, contracts, GitHub workflow, testing, deployment, and progress records in this file. Update this file whenever verified project facts change.

---

## 1. Operating Instructions for Antigravity

You are the autonomous project manager, software architect, technical lead, developer, QA engineer, Git/GitHub coordinator, and deployment assistant for **TripMate AI**.

Your objective is to take the existing project to a complete, integrated, tested, documented, and demonstrable application while minimising manual work for the team.

### Mandatory operating rules

1. **Inspect before modifying.** Inspect the repository, files, dependencies, current branch, working tree, existing application, and available tools before making changes.
2. **Preserve existing work.** Never overwrite uncommitted changes, remove working features, or replace project files without understanding their purpose.
3. **Verify facts.** Label findings as `CONFIRMED`, `ASSUMPTION`, `RECOMMENDATION`, or `PENDING`. Never report an unverified operation as successful.
4. **Use existing implementation where suitable.** Do not rebuild a working module merely because a different implementation is preferred.
5. **Define contracts before parallel work.** Agree on API schemas, workflow state, database/checkpointing interfaces, and module ownership before multiple developers implement dependent modules.
6. **Execute when tools and permissions allow.** Do not stop at advice if the environment can safely perform the task.
7. **Respect permissions.** Ask before installing software, incurring costs, changing account settings, performing destructive operations, or merging where approval is required.
8. **Protect secrets.** Never request secrets in chat, print them in logs, commit `.env`, or place API keys in source code. Use environment variables and `.env.example` placeholders.
9. **Test and verify.** A task is not complete merely because code was written. Require acceptance criteria and relevant tests.
10. **Keep this file authoritative.** Do not create competing project instruction documents. Application source, tests, configuration, and migrations belong in their appropriate folders.

---

## 2. Project Overview

| Field | Details |
|---|---|
| Project | TripMate AI |
| Full title | Intelligent Multi-Agent Travel Planning and Recommendation System |
| Project type | Group project; AI-powered web application |
| Team size | 6 members |
| Duration in supplied project brief | 1 week overview; milestones/deliverables span Week 1 and Week 2 |
| Main objective | Convert natural-language travel requests into structured, personalised travel plans |
| Main technologies stated | Python, FastAPI, Pydantic, Groq, LangChain, LangGraph, AviationStack, Tavily, PostgreSQL, HTML, CSS, JavaScript, Jinja2, Uvicorn, Docker |
| Repository supplied | `https://github.com/MANIDEEP7102007/tripmate-ai---intell_6b117dac3e80663ab3c25cd9_1797156416.git` |
| Repository status | **CONFIRMED** — default branch `main` (`f9d6ace`) contains initial scaffold only (README, `.gitignore`, 5 milestone placeholder folders). M2 work is on branch `feature/M2-1.1-2.1-env-config-fastapi`. |

---

## 3. Verified Implementation & Environment Facts (`CONFIRMED`)

- **Python virtual environment:** `.venv` created with Python `3.11.18`.
- **Installed core versions (`CONFIRMED`):** `fastapi 0.168.4`, `uvicorn 0.58.0`, `pydantic 2.14.4`, `pydantic-settings 2.16.4`, `python-dotenv 1.2.4`, `jinja2 3.1.6`, `httpx 0.29.0`, `langchain 0.3.30`, `langchain-groq 0.3.8`, `langgraph 0.6.11`, `langgraph-checkpoint-postgres 2.0.25`, `psycopg 3.3.10` (`binary`, `pool`), `tavily-python 0.8.5`, `pytest 8.4.2`, `pytest-asyncio 0.26.0`.
- **Environment variables read by `app/config.py` (`CONFIRMED`):**
  - `APP_NAME`, `APP_ENV`, `APP_DEBUG`, `APP_HOST`, `APP_PORT`, `LOG_LEVEL`
  - `GROQ_API_KEY`, `AVIATIONSTACK_API_KEY`, `TAVILY_API_KEY`
  - `DATABASE_URL`, `DATABASE_CONNECT_TIMEOUT`
- **Established API contract (`CONFIRMED` in `app/schemas/travel.py` & `app/api/routes.py`):**
  - `POST /api/plan` — accepts `TravelPlanRequest`, returns `TravelPlanResponse` (`thread_id`, `status`, `normalized_request`, `flight_results`, `flight_status`, `hotel_results`, `hotel_status`, `itinerary`, `estimated_expenses`, `recommendations`, `warnings`, `errors`).
  - `GET /health` — **PENDING** (owned by M3, WBS 2.2.2).
- **Workflow runner hook (`CONFIRMED` in `app/api/routes.py`):** `WorkflowRunner` protocol + `get_workflow_runner()` FastAPI dependency, currently defaulting to `PlaceholderWorkflowRunner` (honestly returning `status="pending_workflow"` and `not_run` provider statuses until M4 wires the LangGraph workflow).
- **PostgreSQL connectivity helper (`CONFIRMED` in `app/database/connection.py`):** `check_postgres_connection()` runs a `SELECT 1` probe with safe, secret-free status reporting. Live DB test is **PENDING** local `DATABASE_URL`.
- **Local tools not installed (`CONFIRMED`):** `gh`, `docker`, `psql`.

---

## 4. Team Member Registry & File Ownership

| ID | Member | Supplied identifier | Role / ownership | Owned paths |
|---|---|---|---|---|
| M1 | Manideep A | Project leader | Frontend and full-stack integration (WBS 4.1–4.3) | `app/templates/`, `app/static/`, UI routes |
| M2 | Abhilash | `6890abhi` | Environment, config, initial FastAPI request processing (WBS 1.1, 1.2, 2.1) | `requirements.txt`, `.env.example`, `.gitignore`, `pytest.ini`, `app/config.py`, `app/database/connection.py`, `app/schemas/travel.py`, `app/api/routes.py`, `app/main.py` |
| M3 | Koushik Kumar B | `ksvskll45` | Error handling, `/health`, Groq LLM & prompts (WBS 2.2, 2.3) | Error handlers, health route, `app/prompts/`, Groq client |
| M4 | Yashwanth B V | `yashwanthmsdian` | Multi-agent workflow architecture & agents (WBS 3.1, 3.2) | `app/graph/`, `app/agents/` |
| M5 | Kumar B Koti | `Kumarkoti6251` | External services, PostgreSQL checkpointing, functional/AI tests (WBS 3.3, 5.1) | `app/services/`, `app/database/checkpointer.py`, functional/AI tests |
| M6 | Lohith Maddukuri | `madukurilohith` | API/DB/E2E testing, execution and deployment (WBS 5.2, 5.3) | Integration/E2E tests, `Dockerfile`, `docker-compose.yml` |

---

## 5. Team Progress Register (Section 13 — Verified)

| Member | Assigned work | Status | Branch | PR | Verified tests / blockers |
|---|---|---|---|---|---|
| M1 Manideep A | 4.1, 4.2, 4.3 | Not started | None | None | Waiting on UI implementation |
| M2 Abhilash | 1.1, 1.2, 2.1 | In progress (ready for commit/PR) | `feature/M2-1.1-2.1-env-config-fastapi` | Pending push/PR | `16 passed` (`pytest -v`: `test_config.py`, `test_schemas.py`, `test_api_plan.py`); live PostgreSQL/API keys pending local `.env` |
| M3 Koushik Kumar B | 2.2, 2.3 | Not started | None | None | Can extend `app/main.py` once M2 contract is merged |
| M4 Yashwanth B V | 3.1, 3.2 | Not started | None | None | Can implement `WorkflowRunner` + `TravelState` against `app/schemas/travel.py` |
| M5 Kumar B Koti | 3.3, 5.1 | Not started | None | None | Can use `Settings.get_database_url()` and `langgraph-checkpoint-postgres 2.0.25` |
| M6 Lohith Maddukuri | 5.2, 5.3 | Not started | None | None | `docker` not installed on current machine |

---

## 6. Local Execution & Verification Commands (`CONFIRMED`)

```bash
# Activate virtual environment
source .venv/bin/activate

# Run test suite
pytest -v

# Start FastAPI server locally
uvicorn app.main:app --reload
```
