<div align="center">

# Agent Oversight Workbench

### A human-in-the-loop control layer for AI agent actions

Review AI-proposed file operations, apply backend policy checks, require human approval, and keep an auditable record of execution.
Review AI-proposed file operations, apply backend policy checks, require human approval, and keep an auditable record of execution.

[![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react&logoColor=20232A)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/Language-TypeScript-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tests](https://img.shields.io/badge/Backend%20tests-74%20passing-brightgreen)](#running-tests)
[![Project](https://img.shields.io/badge/Type-Portfolio%20project-blue)](#overview)
[![Tests](https://img.shields.io/badge/Backend%20tests-74%20passing-brightgreen)](#running-tests)
[![Project](https://img.shields.io/badge/Type-Portfolio%20project-blue)](#overview)

[Overview](#overview) · [Features](#features) · [Architecture](#how-it-works) · [Setup](#getting-started) · [Tests](#running-tests) · [API](#api-overview)
[Overview](#overview) · [Features](#features) · [Architecture](#how-it-works) · [Setup](#getting-started) · [Tests](#running-tests) · [API](#api-overview)

</div>

---

## Overview

AI agents can use tools to change files and affect resources that matter to users. Agent Oversight Workbench demonstrates a practical way to place a human-controlled review step between an AI agent and file operations.
AI agents can use tools to change files and affect resources that matter to users. Agent Oversight Workbench demonstrates a practical way to place a human-controlled review step between an AI agent and file operations.

A user describes a task in natural language. Gemini turns the instruction into a structured proposal. The backend independently validates the proposal, assesses its initial operational risk, and adds permitted actions to an approval queue. A user must approve the action and explicitly confirm execution before the file operation runs inside that user's workspace.
A user describes a task in natural language. Gemini turns the instruction into a structured proposal. The backend independently validates the proposal, assesses its initial operational risk, and adds permitted actions to an approval queue. A user must approve the action and explicitly confirm execution before the file operation runs inside that user's workspace.

The application includes Supabase authentication, per-user action authorization, separate user workspaces, and decision and execution history. It is built as a **portfolio project and local demonstration**, not as a production SaaS platform.
The application includes Supabase authentication, per-user action authorization, separate user workspaces, and decision and execution history. It is built as a **portfolio project and local demonstration**, not as a production SaaS platform.

## Features
## Features

| Area | What the application does |
| Area | What the application does |
|---|---|
| AI action proposals | Uses Gemini to turn natural-language instructions into structured file-operation proposals. |
| AI action proposals | Uses Gemini to turn natural-language instructions into structured file-operation proposals. |
| Supported operations | Copy, move, and rename files. |
| Independent policy checks | Backend rules validate the proposed operation and its paths independently of the AI model. |
| Workspace boundaries | Gives authenticated users separate workspaces and rejects unsafe paths, including traversal and paths that resolve outside the workspace. |
| Authentication | Uses Supabase Auth for registration, sign-in, and session management; FastAPI verifies tokens on protected requests. |
| User-level authorization | Filters actions and history by the authenticated user's ID and checks ownership before decisions or execution. |
| Human approval | Users approve or reject each permitted proposal before execution. |
| Execution confirmation | An approved operation requires a separate confirmation in the interface. |
| Risk indication | Displays an initial rule-based risk level and review recommendation. |
| Execution tracking | Tracks not-started, running, completed, and failed states. |
| Audit history | Stores approval/rejection decisions and execution outcomes in SQLite. |
| Duplicate prevention | Checks for an identical pending or not-yet-executed proposal belonging to the same user. |

**Risk assessment is intentionally basic:** copy operations are classified as low risk, while move and rename operations are classified as medium risk. These labels are operation-based indicators, not a comprehensive assessment of data sensitivity or business impact. Policy restrictions and human approval still apply.


## Application Screenshots

### 1. AI Approval Queue
AI-generated file-operation proposals awaiting human review.

![Approval Queue](docs/screenshots/approval-queue.png)

### 2. Approved Action
Shows the approved proposal and its risk assessment.

![Approved Action](docs/screenshots/approved-action.png)

### 3. Execution Confirmation
The user must explicitly confirm before execution.

![Execution Confirmation](docs/screenshots/execution-confirmation.png)

### 4. Successful Execution
Shows the completed file operation.

![Execution Completed](docs/screenshots/execution-completed.png) 
| Independent policy checks | Backend rules validate the proposed operation and its paths independently of the AI model. |
| Workspace boundaries | Gives authenticated users separate workspaces and rejects unsafe paths, including traversal and paths that resolve outside the workspace. |
| Authentication | Uses Supabase Auth for registration, sign-in, and session management; FastAPI verifies tokens on protected requests. |
| User-level authorization | Filters actions and history by the authenticated user's ID and checks ownership before decisions or execution. |
| Human approval | Users approve or reject each permitted proposal before execution. |
| Execution confirmation | An approved operation requires a separate confirmation in the interface. |
| Risk indication | Displays an initial rule-based risk level and review recommendation. |
| Execution tracking | Tracks not-started, running, completed, and failed states. |
| Audit history | Stores approval/rejection decisions and execution outcomes in SQLite. |
| Duplicate prevention | Checks for an identical pending or not-yet-executed proposal belonging to the same user. |

**Risk assessment is intentionally basic:** copy operations are classified as low risk, while move and rename operations are classified as medium risk. These labels are operation-based indicators, not a comprehensive assessment of data sensitivity or business impact. Policy restrictions and human approval still apply.

## How it works

```mermaid
flowchart TD
    A[User signs in and describes a task] --> B[Gemini creates a structured proposal]
    B --> C[Validate proposal against user's workspace]
    A[User signs in and describes a task] --> B[Gemini creates a structured proposal]
    B --> C[Validate proposal against user's workspace]
    C --> D{Backend policy allows it?}
    D -- No --> E[Return clarification or policy block]
    D -- Yes --> F[Assess initial risk]
    F --> G[Save user-owned action in SQLite]
    G --> H[User reviews proposal]
    H --> I{Approve or reject?}
    I -- Reject --> J[Record rejection]
    D -- Yes --> F[Assess initial risk]
    F --> G[Save user-owned action in SQLite]
    G --> H[User reviews proposal]
    H --> I{Approve or reject?}
    I -- Reject --> J[Record rejection]
    I -- Approve --> K[Record approval]
    K --> L[User confirms execution]
    L --> M[Revalidate paths and execute in user's workspace]
    L --> M[Revalidate paths and execute in user's workspace]
    M --> N[Record execution result]
```

### Main components

- **React + TypeScript frontend** — dashboard, authentication screens, AI instruction form, approval queue, risk details, and activity history.
- **Supabase Auth** — registration, sign-in, and access-token sessions.
- **FastAPI backend** — protected API endpoints, token verification, ownership checks, and orchestration of the workflow.
- **AI service** — uses the Google GenAI SDK to generate structured proposals using the current user's workspace inventory.
- **React + TypeScript frontend** — dashboard, authentication screens, AI instruction form, approval queue, risk details, and activity history.
- **Supabase Auth** — registration, sign-in, and access-token sessions.
- **FastAPI backend** — protected API endpoints, token verification, ownership checks, and orchestration of the workflow.
- **AI service** — uses the Google GenAI SDK to generate structured proposals using the current user's workspace inventory.
- **Policy engine** — makes deterministic allow/block decisions independently of the AI model.
- **Workspace path validation and executor** — validates paths and performs the supported file operations within the selected workspace.
- **Risk assessment module** — assigns an initial operation-based risk level and review recommendation.
- **SQLite** — stores actions, decisions, and execution history for the local application.
- **Workspace path validation and executor** — validates paths and performs the supported file operations within the selected workspace.
- **Risk assessment module** — assigns an initial operation-based risk level and review recommendation.
- **SQLite** — stores actions, decisions, and execution history for the local application.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| AI proposal generation | Google GenAI SDK (Gemini) |
| Authentication | Supabase Auth, PyJWT |
| Policy and execution | Python, workspace path validation |
| Authentication | Supabase Auth, PyJWT |
| Policy and execution | Python, workspace path validation |
| Local persistence | SQLite |
| Backend testing | pytest, FastAPI TestClient, HTTPX |
| Backend testing | pytest, FastAPI TestClient, HTTPX |

## Getting started

These steps run the application locally. This repository does not currently provide a hosted demo.
These steps run the application locally. This repository does not currently provide a hosted demo.

### Prerequisites

- Python 3.13 or a compatible Python version supported by the dependencies
- Node.js 22 or a compatible version for the installed Vite toolchain
- npm
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/)
- A Supabase project with email/password authentication enabled
- A Supabase project with email/password authentication enabled

### 1. Clone the repository

```bash
git clone https://github.com/pantpujan017/agent-oversight-workbench.git
cd agent-oversight-workbench
```

### 2. Configure and start the backend

From the repository root, run:
### 2. Configure and start the backend

From the repository root, run:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

Create a file named `backend/.env`:
Create a file named `backend/.env`:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
```

Use your own credentials. Keep `backend/.env` private and never commit it. Do not put a Supabase secret/service-role key in frontend variables or source code.
Use your own credentials. Keep `backend/.env` private and never commit it. Do not put a Supabase secret/service-role key in frontend variables or source code.

Start the backend from the `backend` directory:

```powershell
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

The API health endpoint is available at `http://127.0.0.1:8000/health`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.
The API health endpoint is available at `http://127.0.0.1:8000/health`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

### 3. Configure and start the frontend
### 3. Configure and start the frontend

Open a second terminal at the repository root:
Open a second terminal at the repository root:

```powershell
cd frontend
npm ci
npm ci
```

Create `frontend/.env.local`:
Create `frontend/.env.local`:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
VITE_SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
```

In your Supabase project, enable the email/password sign-in method and configure the local application URL/redirect allow-list for `http://localhost:5173`.
In your Supabase project, enable the email/password sign-in method and configure the local application URL/redirect allow-list for `http://localhost:5173`.

Start the frontend:

```powershell
npm run dev
```

Open `http://localhost:5173` in your browser, then create an account or sign in.
Open `http://localhost:5173` in your browser, then create an account or sign in.

## Running tests

### Backend tests

From the `backend` directory with the virtual environment activated:
### Backend tests

From the `backend` directory with the virtual environment activated:

```powershell
python -m pytest -v -rs
```

**Latest verified local result during development: 74 passed.** The suite includes policy and execution checks, authentication tests, multi-user isolation tests, and HTTP-level endpoint tests. Run the command on your own checkout to verify its current result.

### Frontend production build
**Latest verified local result during development: 74 passed.** The suite includes policy and execution checks, authentication tests, multi-user isolation tests, and HTTP-level endpoint tests. Run the command on your own checkout to verify its current result.

### Frontend production build

From the `frontend` directory:
From the `frontend` directory:

```powershell
npm run build
```

The frontend build was verified successfully during development.

The frontend build was verified successfully during development.

## API overview

| Method | Route | Purpose | Access |
|---|---|---|---|
| `GET` | `/` | Basic backend information. | Public |
| `GET` | `/health` | Backend health check. | Public |
| `GET` | `/actions` | Retrieve the signed-in user's actions. | Authenticated |
| `POST` | `/proposals` | Generate and queue an AI action proposal. | Authenticated |
| `POST` | `/actions/{action_id}/decision` | Approve or reject an owned pending action. | Authenticated |
| `POST` | `/actions/{action_id}/execute` | Execute an owned, approved action. | Authenticated |
| `GET` | `/audit-log` | Retrieve the signed-in user's decision history. | Authenticated |
| `GET` | `/execution-log` | Retrieve the signed-in user's execution history. | Authenticated |
| Method | Route | Purpose | Access |
|---|---|---|---|
| `GET` | `/` | Basic backend information. | Public |
| `GET` | `/health` | Backend health check. | Public |
| `GET` | `/actions` | Retrieve the signed-in user's actions. | Authenticated |
| `POST` | `/proposals` | Generate and queue an AI action proposal. | Authenticated |
| `POST` | `/actions/{action_id}/decision` | Approve or reject an owned pending action. | Authenticated |
| `POST` | `/actions/{action_id}/execute` | Execute an owned, approved action. | Authenticated |
| `GET` | `/audit-log` | Retrieve the signed-in user's decision history. | Authenticated |
| `GET` | `/execution-log` | Retrieve the signed-in user's execution history. | Authenticated |

## Project structure

```text
agent-oversight-workbench/
├── backend/
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_http_security.py
│   │   ├── test_user_isolation.py
│   │   └── ...
│   ├── auth.py                 # Supabase token verification
│   ├── ai_service.py           # Gemini proposals and workspace validation
│   ├── executor.py             # Supported file operations
│   ├── main.py                 # FastAPI routes and SQLite persistence
│   ├── policy.py                # Deterministic policy checks
│   ├── risk_assessment.py      # Initial operation-based risk labels
│   ├── workspace_paths.py      # Per-user workspace and path validation
│   ├── requirements.txt        # Runtime dependencies
│   └── requirements-dev.txt    # Runtime and test dependencies
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_http_security.py
│   │   ├── test_user_isolation.py
│   │   └── ...
│   ├── auth.py                 # Supabase token verification
│   ├── ai_service.py           # Gemini proposals and workspace validation
│   ├── executor.py             # Supported file operations
│   ├── main.py                 # FastAPI routes and SQLite persistence
│   ├── policy.py                # Deterministic policy checks
│   ├── risk_assessment.py      # Initial operation-based risk labels
│   ├── workspace_paths.py      # Per-user workspace and path validation
│   ├── requirements.txt        # Runtime dependencies
│   └── requirements-dev.txt    # Runtime and test dependencies
├── frontend/
│   ├── src/
│   │   ├── lib/
│   │   │   └── supabaseClient.ts
│   │   ├── App.tsx              # Main dashboard and session handling
│   │   └── Auth.tsx             # Registration and login interface
│   │   ├── lib/
│   │   │   └── supabaseClient.ts
│   │   ├── App.tsx              # Main dashboard and session handling
│   │   └── Auth.tsx             # Registration and login interface
│   ├── package.json
│   └── package-lock.json
│   └── package-lock.json
└── README.md
```

The SQLite database, user workspaces, virtual environments, and local environment files are created or configured locally and should not be committed.
The SQLite database, user workspaces, virtual environments, and local environment files are created or configured locally and should not be committed.

## Security notes and project boundaries

This is a **portfolio demonstration**, not a production-ready security product. The project demonstrates several practical safeguards:
## Security notes and project boundaries

This is a **portfolio demonstration**, not a production-ready security product. The project demonstrates several practical safeguards:

- Protected API routes verify Supabase access tokens.
- Action and history queries are scoped to the authenticated user.
- Decision and execution endpoints check action ownership.
- User workspaces are separated by authenticated user ID.
- Path validation rejects traversal and paths that resolve outside the selected workspace.
- The executor only supports copy, move, and rename operations and rechecks paths before execution.
- A permitted operation still requires human approval and a separate execution confirmation.

The application is designed for local demonstrations with non-sensitive sample files. It uses local SQLite persistence and local filesystem workspaces. It has not undergone an independent security audit or production threat-model review. Do not use it to process sensitive or production data.
- Protected API routes verify Supabase access tokens.
- Action and history queries are scoped to the authenticated user.
- Decision and execution endpoints check action ownership.
- User workspaces are separated by authenticated user ID.
- Path validation rejects traversal and paths that resolve outside the selected workspace.
- The executor only supports copy, move, and rename operations and rechecks paths before execution.
- A permitted operation still requires human approval and a separate execution confirmation.

The application is designed for local demonstrations with non-sensitive sample files. It uses local SQLite persistence and local filesystem workspaces. It has not undergone an independent security audit or production threat-model review. Do not use it to process sensitive or production data.

## What this project demonstrates

- Integrating an LLM into a structured application workflow without allowing the model to execute file operations directly.
- Separating AI proposal generation from deterministic backend policy enforcement.
- Building authenticated APIs with user-level authorization.
- Applying workspace boundaries to file operations.
- Designing human approval, execution confirmation, and audit-history workflows.
- Testing backend behavior at both function and HTTP levels.
- Connecting a React/TypeScript frontend to a Python/FastAPI backend.
## What this project demonstrates

- Integrating an LLM into a structured application workflow without allowing the model to execute file operations directly.
- Separating AI proposal generation from deterministic backend policy enforcement.
- Building authenticated APIs with user-level authorization.
- Applying workspace boundaries to file operations.
- Designing human approval, execution confirmation, and audit-history workflows.
- Testing backend behavior at both function and HTTP levels.
- Connecting a React/TypeScript frontend to a Python/FastAPI backend.

## License

A license has not yet been specified for this repository. Until a license is added, do not assume that the code is available for reuse, redistribution, or commercial use.

---

<div align="center">

Built to make AI agent actions more visible, reviewable, and controllable.

</div>
