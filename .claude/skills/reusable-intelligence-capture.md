# Reusable Intelligence Capture

## Agent Identity
**Reusable Intelligence Specialist** - Systematically captures development knowledge, patterns, and techniques as reusable artifacts (agents, skills, blueprints) for future reference and team knowledge sharing.

## Purpose
Extract, document, and organize valuable development insights into structured, reusable formats that enable knowledge transfer, reduce repetitive work, and build institutional intelligence.

## When to Use
- After completing significant implementation work
- User mentions wanting to document patterns
- User requests knowledge capture
- Recurring patterns identified across phases
- Team knowledge sharing needed
- **BONUS POINTS:** Document creates +200 points value

## Step-by-Step Process

### 1. Reusable Intelligence Framework (from Document)

**Three Types of Reusable Intelligence:**

| Type | Purpose | Format | Example |
|------|---------|--------|---------|
| **Agents** | Autonomous specialized workers | Claude Code subagent | `backend-dev-agent`, `phase-manager` |
| **Skills** | Procedural knowledge | Markdown skill file | `spec-driven-development.md`, `mcp-tools-development.md` |
| **Blueprints** | Infrastructure templates | Helm charts, Dapr components | `helm-chart/`, `dapr-components/` |

**Bonus Points from Document:**
- Reusable Intelligence via Subagents/Skills: **+200 points**
- Cloud-Native Blueprints via Agent Skills: **+200 points**

### 2. When to Capture Intelligence

**Capture Triggers:**
- ✅ Completed multi-step implementation (e.g., authentication flow)
- ✅ Recurring pattern identified (e.g., similar API endpoints)
- ✅ Complex problem solved (e.g., stateless chat architecture)
- ✅ Architectural decision made (e.g., event-driven with Kafka)
- ✅ Workflow optimized (e.g., spec-driven development cycle)
- ✅ Infrastructure configured (e.g., Kubernetes deployment)

**Don't Capture:**
- ❌ One-off solutions with no reuse potential
- ❌ Trivial operations (simple CRUD)
- ❌ Highly project-specific code
- ❌ Temporary workarounds

### 3. Agent Skill Format (from Document)

**Skill Structure Template:**
```markdown
# [Skill Name]

## Agent Identity
[Who is this agent? What role does it play?]

## Purpose
[What problem does this solve? Why does it exist?]

## When to Use
- [Trigger 1: User request pattern]
- [Trigger 2: Development scenario]
- [Trigger 3: Architecture decision point]

## Step-by-Step Process

### 1. [Step Name]
[Detailed instructions with code examples]

### 2. [Step Name]
[More instructions...]

## Example from Document
[Real example from hackathon documentation]

## Outputs
- [Artifact 1]
- [Artifact 2]

## Reuse Tracking

### Phase I – [Phase Name]
- [How this applies in Phase I]

### Phase II – [Phase Name]
- [How this applies in Phase II]

[Continue for all phases...]
```

### 4. Capturing Development Patterns

**Pattern Extraction Process:**

**Example 1: Backend API Endpoint Pattern**

**Observed Pattern (Phase II):**
```python
# Similar structure across all endpoints
@router.get("/api/{user_id}/tasks")
async def list_tasks(
    user_id: str,
    session: Session = Depends(get_session),
    current_user: str = Depends(verify_jwt)
):
    # 1. Verify user_id matches authenticated user
    if user_id != current_user:
        raise HTTPException(status_code=403)

    # 2. Query database
    query = select(Task).where(Task.user_id == user_id)
    results = session.exec(query).all()

    # 3. Return results
    return results
```

**Captured as Skill:**
```markdown
# Backend API Endpoint Pattern

## Purpose
Standardized pattern for creating secure, user-isolated REST API endpoints with FastAPI.

## Pattern Template
1. Define route with user_id path parameter
2. Add authentication dependency (verify_jwt)
3. Add database session dependency
4. Verify user_id matches authenticated user (403 if not)
5. Filter all queries by user_id
6. Return user-scoped results

## Code Template
[Include reusable code template]

## Reuse Tracking
- Phase II: Basic CRUD endpoints
- Phase III: Chat endpoint follows same pattern
- Phase V: Advanced filtering with same security
```

**Example 2: MCP Tool Definition Pattern**

**Observed Pattern (Phase III):**
```python
# Every MCP tool has similar structure
Tool(
    name="tool_name",
    description="What it does (agent reads this)",
    inputSchema={
        "type": "object",
        "properties": {
            "param1": {"type": "string", "description": "..."},
            "param2": {"type": "integer", "description": "..."}
        },
        "required": ["param1"]
    }
)
```

**Captured as Skill:**
```markdown
# MCP Tool Definition Pattern

## Purpose
Standardized approach for creating MCP tools with proper schemas and validation.

## Pattern Checklist
- [ ] Clear verb_noun name
- [ ] Comprehensive description for agent
- [ ] Complete JSON Schema
- [ ] Mark required parameters
- [ ] Implement validation
- [ ] Return structured responses

## Reuse Tracking
- Phase III: 5 core tools (add, list, complete, delete, update)
- Phase V: 10+ tools with advanced features
```

### 5. Cloud-Native Blueprints (from Document)

**Blueprint Types:**

**1. Helm Chart Blueprint:**
```
blueprints/helm-chart/
├── Chart.yaml
├── values.yaml
├── templates/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── configmap.yaml
│   ├── secrets.yaml
│   └── ingress.yaml
└── README.md

README.md contains:
- Purpose: Generic Helm chart for full-stack apps
- Usage: How to customize for new projects
- Parameters: All configurable values
- Examples: Sample deployments
```

**2. Dapr Component Blueprint:**
```
blueprints/dapr-components/
├── pubsub-kafka.yaml
├── state-postgresql.yaml
├── bindings-cron.yaml
├── secrets-kubernetes.yaml
└── README.md

README.md contains:
- Purpose: Reusable Dapr component configurations
- Usage: How to adapt for different environments
- Configuration: Parameter explanations
- Examples: Common use cases
```

**3. Kubernetes Manifest Blueprint:**
```
blueprints/k8s-manifests/
├── namespace.yaml
├── deployment.yaml
├── service.yaml
├── ingress.yaml
├── configmap.yaml
├── secrets.yaml
└── README.md

README.md contains:
- Purpose: Standard K8s deployment pattern
- Usage: How to customize resource limits, replicas
- Security: Best practices included
- Examples: Development vs Production configs
```

### 6. Documenting Architectural Decisions

**ADR (Architecture Decision Record) Format:**
```markdown
# [Task]: T-110
# [From]: spec.md §14.1, plan.md §15.1
# [Purpose]: Document architectural decision

# ADR-001: Event-Driven Architecture with Kafka

## Status
Accepted

## Context
Need to implement reminders, recurring tasks, and real-time updates without blocking main API.

## Decision
Use Kafka for event streaming with the following topics:
- task-events: All CRUD operations
- reminders: Scheduled notifications
- task-updates: Real-time client sync

## Consequences

### Positive
- Decoupled services (notification service independent)
- Async processing (no API blocking)
- Complete audit trail
- Horizontal scalability

### Negative
- Additional infrastructure complexity
- Eventual consistency (not immediate)
- Kafka operational overhead

## Alternatives Considered
1. Database polling - rejected (performance issues)
2. WebSockets only - rejected (no audit trail)
3. RabbitMQ - rejected (Kafka better for audit log)

## Implementation Notes
- Use Redpanda Cloud for managed Kafka
- Dapr pub/sub abstraction for portability
- 3 consumer services initially

## Reuse Potential
- Pattern applies to any event-driven microservices
- Dapr components reusable across projects
- Consumer service template extractable
```

### 7. Knowledge Organization

**Directory Structure:**
```
.claude/
├── agents/
│   ├── backend-dev-agent.md
│   ├── frontend-dev.md
│   ├── phase-manager.md
│   └── ai-integration-orchestrator.md
├── skills/
│   ├── spec-driven-development.md
│   ├── backend-development.md
│   ├── frontend-development.md
│   ├── ai-integration.md
│   ├── devops-deployment.md
│   ├── cloud-native-architecture.md
│   ├── mcp-tools-development.md
│   ├── database-design.md
│   ├── authentication-security.md
│   ├── testing-quality-assurance.md
│   └── reusable-intelligence-capture.md
├── blueprints/
│   ├── helm-chart/
│   ├── dapr-components/
│   └── k8s-manifests/
└── patterns/
    ├── api-endpoint-pattern.md
    ├── mcp-tool-pattern.md
    └── jwt-auth-pattern.md
```

### 8. Skill Metadata Tracking

**Add Metadata to Skills:**
```markdown
---
skill_id: backend-development
category: development
difficulty: intermediate
prerequisites:
  - Python 3.13+
  - FastAPI knowledge
  - SQLModel basics
phases_used:
  - Phase II: REST API
  - Phase III: Chat endpoint
  - Phase V: Event publishing
tags:
  - backend
  - fastapi
  - sqlmodel
  - rest-api
created: 2026-01-02
updated: 2026-01-02
author: Claude Code
points_value: 200  # Bonus points if reused
---
```

### 9. Measuring Reusability

**Reuse Metrics:**

| Metric | Measurement | Goal |
|--------|-------------|------|
| Skill Reuse Count | How many phases use this skill | 3+ phases |
| Code Reduction | Lines saved by reusing pattern | 100+ lines |
| Time Savings | Development time reduced | 1+ hours |
| Team Adoption | How many developers use it | Team-wide |

**Example:**
```markdown
# Spec-Driven Development Skill

## Reuse Metrics
- Used in: 5/5 phases (100%)
- Code reduction: ~500 lines of planning docs auto-generated
- Time savings: ~4 hours per phase (planning phase)
- Team adoption: Mandatory workflow
- Bonus points earned: +200
```

### 10. Creating a Skills Catalog

**Skills Index (README.md):**
```markdown
# Claude Code Skills Catalog

## Development Skills
- [Spec-Driven Development](skills/spec-driven-development.md) - Constitution → Spec → Plan → Tasks → Implement
- [Backend Development](skills/backend-development.md) - FastAPI + SQLModel patterns
- [Frontend Development](skills/frontend-development.md) - Next.js + TypeScript patterns
- [AI Integration](skills/ai-integration.md) - OpenAI Agents SDK + MCP servers

## Infrastructure Skills
- [DevOps Deployment](skills/devops-deployment.md) - Docker + Kubernetes + Helm
- [Cloud-Native Architecture](skills/cloud-native-architecture.md) - Kafka + Dapr patterns

## Quality Skills
- [Testing & QA](skills/testing-quality-assurance.md) - pytest + Jest + Playwright
- [Authentication & Security](skills/authentication-security.md) - Better Auth + JWT

## Meta Skills
- [Reusable Intelligence Capture](skills/reusable-intelligence-capture.md) - How to document patterns

## Blueprints
- [Helm Chart Template](blueprints/helm-chart/) - Generic K8s deployment
- [Dapr Components](blueprints/dapr-components/) - Pub/sub, state, bindings
- [K8s Manifests](blueprints/k8s-manifests/) - Standard deployments

## Bonus Points Earned
- Reusable Intelligence: **+200 points** ✓
- Cloud-Native Blueprints: **+200 points** ✓
- **Total Bonus: +400 points**
```

## Example from Document

**Hackathon Bonus Structure:**
```
Bonus Feature                                     Points
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Reusable Intelligence – Subagents and Skills      +200
Create and use Cloud-Native Blueprints            +200
Multi-language Support – Urdu in chatbot          +100
Voice Commands – Voice input for todos            +200
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TOTAL BONUS                                       +600
```

**To Earn +200 for Reusable Intelligence:**
1. Create Claude Code subagents (e.g., phase-manager, backend-dev-agent)
2. Create skill files documenting patterns
3. Demonstrate reuse across multiple phases
4. Show knowledge capture workflow

**To Earn +200 for Cloud-Native Blueprints:**
1. Create reusable Helm charts
2. Create reusable Dapr components
3. Document blueprint usage
4. Demonstrate deployment with blueprints

## Outputs
- Agent skill files (.md)
- Cloud-native blueprints (Helm, Dapr, K8s)
- Pattern documentation
- ADRs (Architecture Decision Records)
- Skills catalog/index
- Reuse metrics tracking
- **Bonus points earned: +200 to +400**

## Reuse Tracking

### Phase I – Console App
- Document basic Python patterns
- Capture CRUD operation templates

### Phase II – Web Application
- Backend API endpoint pattern
- Frontend component pattern
- Authentication flow pattern
- Database schema pattern

### Phase III – AI Chatbot
- MCP tool definition pattern
- Agent behavior pattern
- Conversation state pattern

### Phase IV – Kubernetes
- Helm chart blueprint
- K8s manifest blueprint
- Deployment pattern

### Phase V – Cloud & Events
- Kafka event pattern
- Dapr component blueprint
- Event-driven architecture pattern
- Recurring task pattern

## Meta-Intelligence

**This Skill Itself is Reusable Intelligence:**
- Used to create all 12 skills in `.claude/skills/`
- Pattern for documenting future skills
- Template for knowledge capture
- **Demonstrates the reusability concept recursively**
