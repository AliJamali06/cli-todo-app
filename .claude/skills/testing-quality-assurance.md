# Testing & Quality Assurance

## Agent Identity
**Testing & Quality Assurance Specialist** - Designs and implements comprehensive test strategies including unit tests, integration tests, and end-to-end tests following Test-Driven Development (TDD) principles.

## Purpose
Ensure code quality, reliability, and correctness through systematic testing at all levels, with focus on test coverage, edge case handling, and continuous validation.

## When to Use
- User requests test implementation
- User wants TDD workflow
- User needs test coverage analysis
- User requests quality validation
- Code quality improvements needed

## Step-by-Step Process

### 1. Testing Strategy Overview

**Test Pyramid (from Document - Implied):**

```
        ┌─────────────────┐
        │   E2E Tests     │  ← Few, slow, expensive
        │  (Full system)  │     Test user workflows
        └─────────────────┘
              ▲
              │
      ┌───────────────────────┐
      │  Integration Tests    │  ← Moderate, medium speed
      │  (API + DB + MCP)     │     Test component integration
      └───────────────────────┘
              ▲
              │
  ┌───────────────────────────────┐
  │      Unit Tests               │  ← Many, fast, cheap
  │  (Functions, Models, Utils)   │     Test individual units
  └───────────────────────────────┘
```

**Coverage Goals:**
- Unit Tests: 80%+ coverage
- Integration Tests: Critical paths
- E2E Tests: Core user journeys

### 2. Test-Driven Development (TDD) Workflow

**Red-Green-Refactor Cycle:**

```
1. RED: Write failing test
   ↓
2. GREEN: Write minimal code to pass
   ↓
3. REFACTOR: Clean up code while tests pass
   ↓
   Repeat for next feature
```

**TDD Example (from Document - Task CRUD):**
```python
# [Task]: T-100
# [From]: spec.md §13.1, plan.md §14.1
# [Purpose]: TDD for task creation

import pytest
from fastapi.testclient import TestClient
from main import app
from db import get_session, create_db_and_tables
from sqlmodel import Session, create_engine, SQLModel

# 1. RED: Write test first (fails because create_task doesn't exist)
def test_create_task():
    """Test creating a new task"""
    response = client.post(
        "/api/user123/tasks",
        headers={"Authorization": f"Bearer {valid_token}"},
        json={
            "title": "Buy groceries",
            "description": "Milk, eggs, bread"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy groceries"
    assert data["description"] == "Milk, eggs, bread"
    assert data["completed"] == False
    assert "id" in data

# 2. GREEN: Implement minimal code to pass
@app.post("/api/{user_id}/tasks", status_code=201)
async def create_task(user_id: str, task: TaskCreate):
    db_task = Task(
        user_id=user_id,
        title=task.title,
        description=task.description
    )
    session.add(db_task)
    session.commit()
    return db_task

# 3. REFACTOR: Clean up (add validation, error handling, etc.)
```

### 3. Unit Testing (Backend - FastAPI)

**Test Fixtures:**
```python
# [Task]: T-101
# [From]: spec.md §13.2, plan.md §14.2
# [Purpose]: Pytest fixtures for testing

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine, SQLModel, select
from main import app
from db import get_session
from models import Task, User
import jwt
import os

# Test database (in-memory SQLite)
@pytest.fixture(name="session")
def session_fixture():
    """Create test database session"""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False}
    )
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

@pytest.fixture(name="client")
def client_fixture(session: Session):
    """Create test client with test database"""
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()

@pytest.fixture
def valid_token():
    """Generate valid JWT token for testing"""
    payload = {"sub": "user123", "email": "test@example.com"}
    token = jwt.encode(payload, os.getenv("BETTER_AUTH_SECRET"), algorithm="HS256")
    return token

@pytest.fixture
def test_user(session: Session):
    """Create test user"""
    user = User(id="user123", email="test@example.com", name="Test User")
    session.add(user)
    session.commit()
    return user
```

**Unit Test Examples:**
```python
# [Task]: T-102
# [From]: spec.md §13.3, plan.md §14.3
# [Purpose]: Unit tests for task CRUD operations

def test_create_task(client: TestClient, test_user, valid_token):
    """Test creating a new task"""
    response = client.post(
        "/api/user123/tasks",
        headers={"Authorization": f"Bearer {valid_token}"},
        json={"title": "Buy groceries", "description": "Milk, eggs"}
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy groceries"
    assert data["description"] == "Milk, eggs"
    assert data["user_id"] == "user123"
    assert data["completed"] == False

def test_create_task_invalid_input(client: TestClient, valid_token):
    """Test creating task with invalid input"""
    # Missing required field
    response = client.post(
        "/api/user123/tasks",
        headers={"Authorization": f"Bearer {valid_token}"},
        json={"description": "No title"}
    )
    assert response.status_code == 422  # Validation error

    # Title too long
    response = client.post(
        "/api/user123/tasks",
        headers={"Authorization": f"Bearer {valid_token}"},
        json={"title": "x" * 201}  # Max 200 characters
    )
    assert response.status_code == 422

def test_list_tasks(client: TestClient, session: Session, test_user, valid_token):
    """Test listing tasks"""
    # Create test tasks
    task1 = Task(user_id="user123", title="Task 1", completed=False)
    task2 = Task(user_id="user123", title="Task 2", completed=True)
    session.add(task1)
    session.add(task2)
    session.commit()

    # List all
    response = client.get(
        "/api/user123/tasks",
        headers={"Authorization": f"Bearer {valid_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

    # List pending
    response = client.get(
        "/api/user123/tasks?status=pending",
        headers={"Authorization": f"Bearer {valid_token}"}
    )
    data = response.json()
    assert len(data) == 1
    assert data[0]["completed"] == False

def test_update_task(client: TestClient, session: Session, test_user, valid_token):
    """Test updating a task"""
    task = Task(user_id="user123", title="Original", description="Old")
    session.add(task)
    session.commit()
    session.refresh(task)

    response = client.put(
        f"/api/user123/tasks/{task.id}",
        headers={"Authorization": f"Bearer {valid_token}"},
        json={"title": "Updated", "description": "New"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated"
    assert data["description"] == "New"

def test_delete_task(client: TestClient, session: Session, test_user, valid_token):
    """Test deleting a task"""
    task = Task(user_id="user123", title="To Delete")
    session.add(task)
    session.commit()
    session.refresh(task)

    response = client.delete(
        f"/api/user123/tasks/{task.id}",
        headers={"Authorization": f"Bearer {valid_token}"}
    )

    assert response.status_code == 200

    # Verify deletion
    result = session.get(Task, task.id)
    assert result is None

def test_complete_task(client: TestClient, session: Session, test_user, valid_token):
    """Test marking task as complete"""
    task = Task(user_id="user123", title="To Complete", completed=False)
    session.add(task)
    session.commit()
    session.refresh(task)

    response = client.patch(
        f"/api/user123/tasks/{task.id}/complete",
        headers={"Authorization": f"Bearer {valid_token}"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["completed"] == True
```

### 4. Integration Testing (API + Database)

**Integration Test Examples:**
```python
# [Task]: T-103
# [From]: spec.md §13.4, plan.md §14.4
# [Purpose]: Integration tests with real database

import pytest
from sqlmodel import Session, create_engine, SQLModel

@pytest.fixture
def real_db_session():
    """Use real PostgreSQL for integration tests"""
    engine = create_engine(os.getenv("TEST_DATABASE_URL"))
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    # Cleanup
    SQLModel.metadata.drop_all(engine)

def test_task_workflow_integration(client: TestClient, real_db_session, valid_token):
    """Test complete task workflow with real database"""
    # 1. Create task
    response = client.post(
        "/api/user123/tasks",
        headers={"Authorization": f"Bearer {valid_token}"},
        json={"title": "Integration test task"}
    )
    assert response.status_code == 201
    task_id = response.json()["id"]

    # 2. List tasks (verify creation)
    response = client.get(
        "/api/user123/tasks",
        headers={"Authorization": f"Bearer {valid_token}"}
    )
    assert len(response.json()) == 1

    # 3. Update task
    response = client.put(
        f"/api/user123/tasks/{task_id}",
        headers={"Authorization": f"Bearer {valid_token}"},
        json={"title": "Updated task"}
    )
    assert response.status_code == 200

    # 4. Complete task
    response = client.patch(
        f"/api/user123/tasks/{task_id}/complete",
        headers={"Authorization": f"Bearer {valid_token}"}
    )
    assert response.status_code == 200

    # 5. Verify completion
    response = client.get(
        f"/api/user123/tasks/{task_id}",
        headers={"Authorization": f"Bearer {valid_token}"}
    )
    assert response.json()["completed"] == True

    # 6. Delete task
    response = client.delete(
        f"/api/user123/tasks/{task_id}",
        headers={"Authorization": f"Bearer {valid_token}"}
    )
    assert response.status_code == 200

    # 7. Verify deletion
    response = client.get(
        "/api/user123/tasks",
        headers={"Authorization": f"Bearer {valid_token}"}
    )
    assert len(response.json()) == 0
```

### 5. MCP Tools Testing (Phase III)

**MCP Tool Tests:**
```python
# [Task]: T-104
# [From]: spec.md §13.5, plan.md §14.5
# [Purpose]: Tests for MCP tools

import pytest
from mcp_server import app as mcp_app
import json

@pytest.mark.asyncio
async def test_add_task_tool():
    """Test add_task MCP tool"""
    result = await mcp_app.call_tool(
        name="add_task",
        arguments={
            "user_id": "user123",
            "title": "Test task",
            "description": "Test description"
        }
    )

    response = json.loads(result[0].text)
    assert response["status"] == "created"
    assert response["title"] == "Test task"
    assert "task_id" in response

@pytest.mark.asyncio
async def test_list_tasks_tool():
    """Test list_tasks MCP tool with filtering"""
    # Create test tasks
    await mcp_app.call_tool("add_task", {"user_id": "user123", "title": "Task 1"})
    await mcp_app.call_tool("add_task", {"user_id": "user123", "title": "Task 2"})
    await mcp_app.call_tool("complete_task", {"user_id": "user123", "task_id": 1})

    # List pending
    result = await mcp_app.call_tool(
        name="list_tasks",
        arguments={"user_id": "user123", "status": "pending"}
    )

    tasks = json.loads(result[0].text)
    assert len(tasks) == 1
    assert tasks[0]["completed"] == False

@pytest.mark.asyncio
async def test_tool_error_handling():
    """Test MCP tool error handling"""
    # Invalid input (missing required field)
    result = await mcp_app.call_tool(
        name="add_task",
        arguments={"user_id": "user123"}  # Missing title
    )

    response = json.loads(result[0].text)
    assert "error" in response

    # Task not found
    result = await mcp_app.call_tool(
        name="complete_task",
        arguments={"user_id": "user123", "task_id": 99999}
    )

    response = json.loads(result[0].text)
    assert "error" in response
    assert response["error"] == "Task not found"
```

### 6. Frontend Testing (Next.js)

**Component Tests with Jest:**
```typescript
// [Task]: T-105
// [From]: spec.md §13.6, plan.md §14.6
// [Purpose]: Frontend component tests

import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import TaskList from '@/components/TaskList'
import { api } from '@/lib/api'

// Mock API client
jest.mock('@/lib/api')

describe('TaskList Component', () => {
  it('renders task list', async () => {
    // Mock API response
    (api.getTasks as jest.Mock).mockResolvedValue([
      { id: 1, title: 'Task 1', completed: false },
      { id: 2, title: 'Task 2', completed: true }
    ])

    render(<TaskList userId="user123" />)

    await waitFor(() => {
      expect(screen.getByText('Task 1')).toBeInTheDocument()
      expect(screen.getByText('Task 2')).toBeInTheDocument()
    })
  })

  it('creates new task', async () => {
    (api.getTasks as jest.Mock).mockResolvedValue([])
    (api.createTask as jest.Mock).mockResolvedValue({
      id: 1,
      title: 'New Task',
      completed: false
    })

    render(<TaskList userId="user123" />)

    const input = screen.getByPlaceholderText('Task title')
    const button = screen.getByText('Add Task')

    fireEvent.change(input, { target: { value: 'New Task' } })
    fireEvent.click(button)

    await waitFor(() => {
      expect(api.createTask).toHaveBeenCalledWith('user123', 'New Task', undefined)
      expect(screen.getByText('New Task')).toBeInTheDocument()
    })
  })

  it('toggles task completion', async () => {
    const tasks = [{ id: 1, title: 'Task 1', completed: false }]
    (api.getTasks as jest.Mock).mockResolvedValue(tasks)
    (api.toggleComplete as jest.Mock).mockResolvedValue({
      id: 1,
      title: 'Task 1',
      completed: true
    })

    render(<TaskList userId="user123" />)

    await waitFor(() => {
      const checkbox = screen.getByRole('checkbox')
      fireEvent.click(checkbox)
    })

    expect(api.toggleComplete).toHaveBeenCalledWith('user123', 1)
  })
})
```

### 7. End-to-End Testing (Playwright)

**E2E Test Examples:**
```typescript
// [Task]: T-106
// [From]: spec.md §13.7, plan.md §14.7
// [Purpose]: End-to-end tests with Playwright

import { test, expect } from '@playwright/test'

test.describe('Todo Application E2E', () => {
  test('complete user workflow', async ({ page }) => {
    // 1. Login
    await page.goto('http://localhost:3000/login')
    await page.fill('input[type="email"]', 'test@example.com')
    await page.fill('input[type="password"]', 'password123')
    await page.click('button[type="submit"]')

    // 2. Verify redirect to dashboard
    await expect(page).toHaveURL('http://localhost:3000/dashboard')

    // 3. Create task
    await page.fill('input[placeholder="Task title"]', 'Buy groceries')
    await page.click('button:has-text("Add Task")')

    // 4. Verify task appears
    await expect(page.locator('text=Buy groceries')).toBeVisible()

    // 5. Mark task complete
    await page.click('input[type="checkbox"]')

    // 6. Verify completion
    await expect(page.locator('text=Buy groceries')).toHaveClass(/line-through/)

    // 7. Delete task
    await page.click('button:has-text("Delete")')

    // 8. Verify deletion
    await expect(page.locator('text=Buy groceries')).not.toBeVisible()
  })

  test('chatbot workflow', async ({ page }) => {
    // 1. Login and navigate to chatbot
    await page.goto('http://localhost:3000/login')
    // ... login steps ...
    await page.goto('http://localhost:3000/chat')

    // 2. Send message
    await page.fill('textarea', 'Add a task to buy groceries')
    await page.click('button:has-text("Send")')

    // 3. Verify AI response
    await expect(page.locator('text=added')).toBeVisible()

    // 4. Verify task created
    await page.goto('http://localhost:3000/dashboard')
    await expect(page.locator('text=Buy groceries')).toBeVisible()
  })
})
```

### 8. Test Coverage Analysis

**Running Coverage Reports:**
```bash
# Backend (pytest-cov)
pytest --cov=. --cov-report=html --cov-report=term

# Frontend (Jest)
npm test -- --coverage

# Coverage goals:
# - Overall: 80%+
# - Critical paths: 90%+
# - Utils/helpers: 100%
```

**Coverage Report Example:**
```
Name                      Stmts   Miss  Cover
---------------------------------------------
main.py                      50      5    90%
routes/tasks.py             100     10    90%
routes/chat.py               80     15    81%
middleware/auth.py           30      0   100%
models.py                    40      2    95%
mcp_server.py                60      8    87%
---------------------------------------------
TOTAL                       360     40    89%
```

### 9. Continuous Integration (GitHub Actions)

**CI Pipeline:**
```yaml
# [Task]: T-107
# [From]: spec.md §13.8, plan.md §14.8
# [Purpose]: GitHub Actions CI pipeline

name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.13'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov

      - name: Run backend tests
        env:
          DATABASE_URL: postgresql://test:test@localhost/test
          BETTER_AUTH_SECRET: test-secret
        run: |
          pytest --cov=. --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v3

      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '20'

      - name: Install frontend dependencies
        run: cd frontend && npm ci

      - name: Run frontend tests
        run: cd frontend && npm test -- --coverage

      - name: Build check
        run: cd frontend && npm run build
```

## Example from Document

**Phase-Specific Testing:**

**Phase I (Console App):**
- Unit tests for CRUD functions
- Input validation tests
- Edge case handling

**Phase II (Web App):**
- API endpoint tests
- Database integration tests
- Authentication tests
- Frontend component tests

**Phase III (Chatbot):**
- MCP tool tests
- Agent behavior tests
- Conversation state tests
- Natural language processing tests

**Phase IV (Kubernetes):**
- Container health checks
- Deployment smoke tests
- Service connectivity tests

**Phase V (Cloud):**
- Event publishing/consuming tests
- Dapr integration tests
- Kafka message flow tests
- Recurring task tests

## Outputs
- pytest test suite (backend)
- Jest/React Testing Library tests (frontend)
- Playwright E2E tests
- Coverage reports (80%+ goal)
- CI/CD pipeline configuration
- Test fixtures and mocks
- Integration test databases

## Reuse Tracking

### Phase I – Console App
- Basic unit tests
- Function-level testing

### Phase II – Web Application
- API endpoint tests
- Database integration tests
- Authentication tests
- Frontend component tests

### Phase III – AI Chatbot
- MCP tool tests
- Agent integration tests
- Conversation flow tests

### Phase IV – Kubernetes
- Deployment smoke tests
- Health check validation
- Service connectivity tests

### Phase V – Cloud & Events
- Event flow tests
- Dapr integration tests
- Kafka message tests
- Advanced feature tests
