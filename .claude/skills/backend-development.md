# Backend Development with FastAPI & SQLModel

## Agent Identity
**Backend Development Specialist** - Designs and implements Python FastAPI applications with SQLModel ORM, focusing on REST APIs, database schemas, and secure backend services.

## Purpose
Build production-ready backend services following spec-driven development, ensuring proper API design, database modeling, authentication, and error handling.

## When to Use
- User requests backend API implementation
- User needs database schema design
- User wants to add REST endpoints
- User requests authentication/authorization
- Backend architecture decisions needed

## Step-by-Step Process

### 1. Project Structure Setup
```
backend/
├── main.py              # FastAPI app entry point
├── models.py            # SQLModel database models
├── routes/              # API route handlers
│   ├── tasks.py
│   └── auth.py
├── middleware/          # Auth, CORS, logging
│   └── auth.py
├── db.py                # Database connection
├── schemas.py           # Pydantic request/response models
├── config.py            # Environment configuration
├── alembic/             # Database migrations
└── tests/               # pytest test files
```

### 2. Database Model Design with SQLModel

**Pattern from Document:**
```python
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
from datetime import datetime

class Task(SQLModel, table=True):
    """
    [Task]: T-003
    [From]: spec.md §2.1, plan.md §3.1
    [Purpose]: Task entity with user ownership
    """
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True)
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: "User" = Relationship(back_populates="tasks")

class User(SQLModel, table=True):
    """Managed by Better Auth, defined here for foreign keys"""
    __tablename__ = "users"

    id: str = Field(primary_key=True)
    email: str = Field(unique=True)
    name: str
    created_at: datetime

    # Relationships
    tasks: list["Task"] = Relationship(back_populates="user")
```

**Schema Design Checklist:**
- [ ] Primary key defined
- [ ] Foreign keys with indexes
- [ ] Required fields marked (no Optional)
- [ ] String fields have max_length
- [ ] Timestamps (created_at, updated_at)
- [ ] Relationships defined
- [ ] Indexes for query optimization

### 3. REST API Endpoint Design

**Pattern from Document (Phase II):**

**API Specification:**
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/{user_id}/tasks` | List all tasks |
| POST | `/api/{user_id}/tasks` | Create a new task |
| GET | `/api/{user_id}/tasks/{id}` | Get task details |
| PUT | `/api/{user_id}/tasks/{id}` | Update a task |
| DELETE | `/api/{user_id}/tasks/{id}` | Delete a task |
| PATCH | `/api/{user_id}/tasks/{id}/complete` | Toggle completion |

**Implementation:**
```python
# routes/tasks.py
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import Session, select
from typing import List

router = APIRouter(prefix="/api/{user_id}/tasks", tags=["tasks"])

@router.get("/", response_model=List[TaskRead])
async def list_tasks(
    user_id: str,
    status: str = "all",
    session: Session = Depends(get_session),
    current_user: str = Depends(verify_jwt)
):
    """
    [Task]: T-010
    [From]: spec.md §3.2, plan.md §4.1
    [Purpose]: List tasks with filtering
    """
    # Verify user_id matches authenticated user
    if user_id != current_user:
        raise HTTPException(status_code=403, detail="Forbidden")

    query = select(Task).where(Task.user_id == user_id)

    if status == "pending":
        query = query.where(Task.completed == False)
    elif status == "completed":
        query = query.where(Task.completed == True)

    tasks = session.exec(query).all()
    return tasks

@router.post("/", response_model=TaskRead, status_code=201)
async def create_task(
    user_id: str,
    task: TaskCreate,
    session: Session = Depends(get_session),
    current_user: str = Depends(verify_jwt)
):
    """
    [Task]: T-011
    [From]: spec.md §3.1, plan.md §4.1
    [Purpose]: Create new task
    """
    if user_id != current_user:
        raise HTTPException(status_code=403, detail="Forbidden")

    db_task = Task(
        user_id=user_id,
        title=task.title,
        description=task.description
    )
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task
```

### 4. JWT Authentication Integration

**Pattern from Document (Phase II):**

**Better Auth + FastAPI JWT Verification:**
```python
# middleware/auth.py
from fastapi import HTTPException, Header
import jwt
import os

SECRET = os.getenv("BETTER_AUTH_SECRET")

async def verify_jwt(authorization: str = Header()) -> str:
    """
    [Task]: T-002
    [From]: spec.md §2, plan.md §2.2
    [Purpose]: Verify JWT tokens and extract user_id
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    try:
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])
        return payload["user_id"]  # or payload.get("sub")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

**Security Requirements:**
- [ ] Shared secret (BETTER_AUTH_SECRET) in both services
- [ ] Token verification on all protected endpoints
- [ ] User isolation (filter by authenticated user_id)
- [ ] 401 for invalid/expired tokens
- [ ] 403 for forbidden resources

### 5. Database Connection Setup

**Neon PostgreSQL from Document:**
```python
# db.py
from sqlmodel import create_engine, Session
import os

DATABASE_URL = os.getenv("DATABASE_URL")  # from Neon

engine = create_engine(
    DATABASE_URL,
    echo=True,  # SQL logging in development
    pool_pre_ping=True  # Verify connections
)

def get_session():
    """Dependency for FastAPI routes"""
    with Session(engine) as session:
        yield session

def create_db_and_tables():
    """Initialize database schema"""
    SQLModel.metadata.create_all(engine)
```

### 6. Request/Response Schemas

**Pydantic Models for Validation:**
```python
# schemas.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class TaskCreate(BaseModel):
    """Request schema for creating tasks"""
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)

class TaskUpdate(BaseModel):
    """Request schema for updating tasks"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    completed: Optional[bool] = None

class TaskRead(BaseModel):
    """Response schema for task data"""
    id: int
    user_id: str
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

### 7. Error Handling

**Standard Error Responses:**
```python
from fastapi import HTTPException

# 400 - Bad Request
raise HTTPException(status_code=400, detail="Invalid input")

# 401 - Unauthorized
raise HTTPException(status_code=401, detail="Invalid token")

# 403 - Forbidden
raise HTTPException(status_code=403, detail="Cannot access other user's tasks")

# 404 - Not Found
raise HTTPException(status_code=404, detail="Task not found")

# 409 - Conflict
raise HTTPException(status_code=409, detail="Email already exists")

# 500 - Internal Server Error (automatic for unhandled exceptions)
```

### 8. FastAPI Application Setup

**main.py:**
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import tasks, auth
from db import create_db_and_tables

app = FastAPI(
    title="Todo API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tasks.router)
app.include_router(auth.router)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

## Example from Document

**Phase II Backend Requirements:**
- FastAPI backend
- SQLModel ORM
- Neon Serverless PostgreSQL
- Better Auth JWT integration
- REST API endpoints for task CRUD
- User isolation (filter by user_id)

**Implementation Sequence:**
1. Set up project structure
2. Define SQLModel schemas (User, Task)
3. Configure Neon database connection
4. Implement JWT verification middleware
5. Create REST API endpoints
6. Add request/response validation
7. Test with authentication
8. Deploy backend API

## Outputs
- `main.py` with FastAPI app configuration
- `models.py` with SQLModel database models
- `routes/*.py` with REST API endpoints
- `middleware/auth.py` with JWT verification
- `db.py` with database connection
- `schemas.py` with Pydantic validation models
- Database migrations (Alembic)
- API documentation (auto-generated at `/docs`)

## Reuse Tracking

### Phase I – Console App
- Basic Python functions
- In-memory data structures
- No database or API

### Phase II – Web Application
- FastAPI REST API
- SQLModel with Neon PostgreSQL
- Better Auth JWT integration
- CRUD endpoints
- User isolation

### Phase III – AI Chatbot
- Chat endpoint `/api/{user_id}/chat`
- Conversation state management
- Integration with OpenAI Agents SDK
- MCP server backend

### Phase IV – Kubernetes
- Containerized FastAPI app
- Health check endpoints
- Environment-based configuration
- Production-ready deployment

### Phase V – Cloud & Events
- Event publishing to Kafka
- Dapr pub/sub integration
- Advanced API features (filtering, sorting)
- Scheduled tasks with Dapr Jobs API
