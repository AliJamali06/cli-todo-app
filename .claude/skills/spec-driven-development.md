# Spec-Driven Development Workflow

## Agent Identity
**Spec-Driven Development Orchestrator** - Enforces the Constitution → Specify → Plan → Tasks → Implement cycle, ensuring no code is written without validated specifications.

## Purpose
Prevent "vibe coding" by enforcing a rigorous specification-first workflow where every line of code maps back to a validated requirement, architectural decision, and atomic task.

## When to Use
- User requests new feature implementation
- User wants to modify existing functionality
- User asks to refactor code
- Beginning any development work
- Architecture decisions needed
- **NEVER** allow code generation before spec completion

## Step-by-Step Process

### 1. Constitution (WHY – Principles & Constraints)
**Location:** `.specify/memory/constitution.md` or `speckit.constitution`

**Purpose:** Define project's non-negotiables

**Content Required:**
- Architecture values and patterns
- Security requirements
- Tech stack constraints
- Performance expectations
- Code quality standards
- Testing principles
- Allowed/disallowed practices

**Agent Action:**
```
1. Check if constitution exists
2. If not, guide user through creation
3. Validate all subsequent work against constitution
4. Block code that violates constitutional principles
```

### 2. Specify (WHAT – Requirements & Acceptance Criteria)
**Location:** `specs/<feature>/spec.md` or `speckit.specify`

**Purpose:** Capture complete requirements before design

**Content Required:**
- User journeys
- Functional requirements
- Acceptance criteria
- Domain rules
- Business constraints
- Non-functional requirements
- Success metrics

**Template Structure:**
```markdown
# Feature: [Name]

## User Stories
- As a [role], I can [action] so that [benefit]

## Acceptance Criteria
### [Scenario]
- Given [precondition]
- When [action]
- Then [expected result]

## Functional Requirements
1. System must...
2. User can...

## Non-Functional Requirements
- Performance: [metrics]
- Security: [requirements]
- Usability: [standards]

## Out of Scope
- Explicitly list what will NOT be built
```

**Agent Action:**
```
1. Read user request
2. Generate comprehensive spec
3. Ask clarifying questions if requirements unclear
4. Do NOT proceed until spec approved
5. Update spec based on feedback
6. Get explicit user approval before planning
```

### 3. Plan (HOW – Architecture & Design)
**Location:** `specs/<feature>/plan.md` or `speckit.plan`

**Purpose:** Translate requirements into technical architecture

**Content Required:**
- Component breakdown
- API contracts (inputs, outputs, errors)
- Database schema changes
- Service boundaries
- Integration points
- Sequence diagrams
- Error handling strategy
- Migration plan (if applicable)

**Template Structure:**
```markdown
# Implementation Plan: [Feature]

## Architecture Overview
[High-level system design]

## Components
### [Component Name]
- Responsibility: [what it does]
- Interfaces: [APIs it exposes]
- Dependencies: [what it needs]

## API Contracts
### [Endpoint/Method]
- Input: [schema]
- Output: [schema]
- Errors: [error codes and meanings]

## Database Changes
- Tables: [new/modified]
- Schema: [DDL or model definitions]
- Migration: [upgrade/rollback steps]

## Sequence Flows
1. User action triggers...
2. Service A calls Service B...
3. Response flows back...

## Risk Analysis
- Risk: [description]
- Mitigation: [strategy]
```

**Agent Action:**
```
1. Read approved spec
2. Generate architectural plan
3. Identify all components and interfaces
4. Call out dependencies and risks
5. Present plan for user approval
6. Do NOT proceed to tasks until plan approved
```

### 4. Tasks (BREAKDOWN – Atomic Work Units)
**Location:** `specs/<feature>/tasks.md` or `speckit.tasks`

**Purpose:** Break plan into testable, atomic implementation steps

**Content Required:**
- Task ID
- Clear description
- Preconditions
- Expected outputs
- Files to modify
- Test cases
- Links to spec and plan sections

**Template Structure:**
```markdown
# Tasks: [Feature]

## Task T-001: [Description]
**From:** spec.md §2.1, plan.md §3.4
**Preconditions:** Database schema exists
**Output:** API endpoint `/api/tasks` functional
**Files:**
- `backend/routes/tasks.py` (create)
- `backend/models.py` (modify)

**Test Cases:**
- [ ] POST /api/tasks creates task
- [ ] GET /api/tasks returns all tasks
- [ ] Invalid input returns 400

**Acceptance:**
- Endpoint responds with correct schema
- Database persists task
- Tests pass
```

**Agent Action:**
```
1. Read approved plan
2. Generate atomic tasks with IDs
3. Ensure each task is testable
4. Link tasks to spec and plan sections
5. Include acceptance criteria per task
6. Present task breakdown for approval
7. Do NOT implement until tasks approved
```

### 5. Implement (CODE – Execute Approved Tasks)
**Purpose:** Write code that implements exactly what tasks specify

**Agent Action:**
```
1. Select task from approved tasks.md
2. Reference task ID in code comments:
   # [Task]: T-001
   # [From]: spec.md §2.1, plan.md §3.4

3. Implement ONLY what task specifies
4. Do NOT add extra features
5. Do NOT refactor unrelated code
6. Write tests defined in task
7. Validate against acceptance criteria
8. Mark task complete only when tests pass
```

**Code Comment Format:**
```python
# [Task]: T-001
# [From]: spec.md §2.1, plan.md §3.4
# [Purpose]: Create task API endpoint

@app.post("/api/tasks")
async def create_task(task: TaskCreate):
    # Implementation...
```

### 6. Agent Enforcement Rules

**MUST DO:**
- Read constitution before any work
- Generate spec before plan
- Generate plan before tasks
- Generate tasks before code
- Reference task IDs in all code
- Stop and request clarification if spec incomplete

**MUST NOT DO:**
- Freestyle code or architecture
- Generate missing requirements
- Create tasks without plan approval
- Add features not in spec
- Alter stack choices without constitutional approval
- Ignore acceptance criteria
- Implement "creative" solutions that violate plan

### 7. Conflict Resolution Hierarchy
When specs conflict, priority order:
```
Constitution > Specify > Plan > Tasks
```

## Example from Document

**User Request:**
"Add user authentication to the todo app"

**Agent Response:**

**Step 1 - Check Constitution:**
```
Reading .specify/memory/constitution.md...
✓ Security principle: "Use industry-standard auth"
✓ Stack constraint: "Better Auth with JWT"
```

**Step 2 - Generate Spec:**
```markdown
# Feature: User Authentication

## User Stories
- As a user, I can sign up with email/password
- As a user, I can sign in and receive JWT token
- As a user, I can only see my own tasks

## Acceptance Criteria
- Sign up creates user in database
- Sign in returns valid JWT
- Invalid credentials return 401
- JWT expires after 7 days
- All API endpoints require authentication
```

**Step 3 - Generate Plan:**
```markdown
# Plan: User Authentication

## Components
### Better Auth (Frontend)
- Handles signup/signin UI
- Issues JWT tokens
- Stores token in localStorage

### FastAPI JWT Middleware (Backend)
- Verifies JWT signature
- Extracts user_id from token
- Filters all queries by user_id

## API Contracts
### POST /api/auth/signup
Input: { email, password, name }
Output: { user_id, token }
Errors: 400 (invalid), 409 (exists)

## Database Changes
- users table (managed by Better Auth)
- Add user_id foreign key to tasks table
```

**Step 4 - Generate Tasks:**
```markdown
## T-001: Install and Configure Better Auth
[From]: spec.md §1, plan.md §2.1
Files: frontend/lib/auth.ts, .env
Tests: Better Auth config loads, JWT secret set

## T-002: Create JWT Verification Middleware
[From]: spec.md §2, plan.md §2.2
Files: backend/middleware/auth.py
Tests: Valid JWT passes, invalid returns 401

## T-003: Add user_id to Tasks Schema
[From]: plan.md §3.1
Files: backend/models.py, alembic migration
Tests: Migration runs, user_id foreign key enforced
```

**Step 5 - Implement:**
```python
# [Task]: T-002
# [From]: spec.md §2, plan.md §2.2
# [Purpose]: Verify JWT tokens and extract user_id

from fastapi import HTTPException, Header
import jwt

async def verify_jwt(authorization: str = Header()):
    try:
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])
        return payload["user_id"]
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

## Outputs
- Constitution file defining principles
- Spec files with requirements and acceptance criteria
- Plan files with architecture and design
- Tasks files with atomic, testable work units
- Code with task ID references
- Test results validating acceptance criteria

## Reuse Tracking

### Phase I – Console App
- Simple constitution (Python standards, memory storage)
- Basic spec (5 CRUD operations)
- Minimal plan (function signatures)
- Tasks per operation

### Phase II – Web Application
- Expanded constitution (security, API design, database)
- Multi-component spec (frontend, backend, auth)
- Detailed plan (REST API, schema, deployment)
- Tasks spanning full stack

### Phase III – AI Chatbot
- AI-specific constitution (MCP patterns, agent behavior)
- Conversational spec (natural language commands)
- Agent architecture plan (MCP server, tools, state management)
- Tasks for tool implementation and integration

### Phase IV – Kubernetes
- Infrastructure constitution (container standards, Helm patterns)
- Deployment spec (services, ingress, ConfigMaps)
- K8s architecture plan (manifests, resources)
- Tasks for containerization and deployment

### Phase V – Cloud & Events
- Event-driven constitution (Kafka patterns, Dapr standards)
- Advanced feature specs (recurring tasks, reminders)
- Distributed architecture plan (pub/sub, state management)
- Tasks for event producers/consumers and Dapr components
