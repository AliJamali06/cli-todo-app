# Authentication & Security Implementation

## Agent Identity
**Authentication & Security Specialist** - Implements secure authentication flows using Better Auth with JWT, enforces authorization rules, and ensures application security following OWASP best practices.

## Purpose
Protect application resources through proper authentication, authorization, and security controls, ensuring users can only access their own data and preventing common vulnerabilities.

## When to Use
- User requests authentication implementation
- User needs authorization/access control
- User wants JWT token handling
- User requests security improvements
- Security vulnerabilities identified

## Step-by-Step Process

### 1. Authentication Architecture (from Document - Phase II)

**Better Auth + FastAPI JWT Pattern:**

```
┌─────────────────────────────────────────────────────────────┐
│  Frontend (Next.js)                                         │
│  - Better Auth client                                       │
│  - Handles signup/signin UI                                 │
│  - Issues JWT tokens                                        │
│  - Stores token in localStorage                             │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   │ JWT Token in Authorization Header
                   │ Authorization: Bearer eyJhbGc...
                   ▼
┌─────────────────────────────────────────────────────────────┐
│  Backend (FastAPI)                                          │
│  - JWT Verification Middleware                              │
│  - Verifies signature with shared secret                    │
│  - Extracts user_id from token                              │
│  - Filters all queries by user_id                           │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   │ Authenticated Requests Only
                   ▼
┌─────────────────────────────────────────────────────────────┐
│  Database (Neon PostgreSQL)                                 │
│  - User data filtered by user_id                            │
│  - Data isolation enforced                                  │
└─────────────────────────────────────────────────────────────┘
```

**Key Security Principle from Document:**
> "The REST API endpoints stay the same, but every request now must include a JWT token, and all responses are filtered to only include that user's data."

### 2. Better Auth Frontend Setup

**Installation:**
```bash
npm install better-auth
```

**Configuration (lib/auth.ts):**
```typescript
// [Task]: T-090
// [From]: spec.md §12.1, plan.md §13.1
// [Purpose]: Better Auth configuration with JWT

import { BetterAuth } from "better-auth"

export const auth = new BetterAuth({
  // Shared secret (CRITICAL: Must match backend)
  secret: process.env.BETTER_AUTH_SECRET!,

  // Database connection (Better Auth manages user table)
  database: {
    provider: "postgresql",
    url: process.env.DATABASE_URL!
  },

  // Email/password authentication
  emailAndPassword: {
    enabled: true,
    requireEmailVerification: false  // Enable in production
  },

  // Session configuration
  session: {
    expiresIn: 60 * 60 * 24 * 7,  // 7 days
    updateAge: 60 * 60 * 24  // Update every day
  },

  // JWT plugin (CRITICAL for backend verification)
  jwt: {
    enabled: true,
    expiresIn: 60 * 60 * 24 * 7  // 7 days
  }
})

export type Session = typeof auth.session
```

**Environment Variables (.env.local):**
```bash
# CRITICAL: Same secret in frontend and backend
BETTER_AUTH_SECRET=your-secret-key-minimum-32-characters-long

# Database URL (Better Auth creates users table)
DATABASE_URL=postgresql://user:password@host/db
```

### 3. Authentication UI Components

**Signup Page:**
```typescript
// [Task]: T-091
// [From]: spec.md §12.2, plan.md §13.2
// [Purpose]: User signup with Better Auth

"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { auth } from "@/lib/auth"

export default function SignupPage() {
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [name, setName] = useState("")
  const [error, setError] = useState("")
  const router = useRouter()

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError("")

    try {
      const result = await auth.signUp({
        email,
        password,
        name
      })

      // Store JWT token
      localStorage.setItem("auth_token", result.token)
      localStorage.setItem("user_id", result.user.id)

      router.push("/dashboard")
    } catch (err) {
      setError(err instanceof Error ? err.message : "Signup failed")
    }
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-md mx-auto p-6 space-y-4">
      <h1 className="text-2xl font-bold">Sign Up</h1>

      {error && <div className="text-red-500 p-3 bg-red-50 rounded">{error}</div>}

      <input
        type="text"
        placeholder="Name"
        value={name}
        onChange={(e) => setName(e.target.value)}
        className="w-full px-4 py-2 border rounded"
        required
      />

      <input
        type="email"
        placeholder="Email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        className="w-full px-4 py-2 border rounded"
        required
      />

      <input
        type="password"
        placeholder="Password (min 8 characters)"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        className="w-full px-4 py-2 border rounded"
        minLength={8}
        required
      />

      <button
        type="submit"
        className="w-full px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
      >
        Sign Up
      </button>
    </form>
  )
}
```

**Login Page:**
```typescript
// [Task]: T-092
// [From]: spec.md §12.3, plan.md §13.3
// [Purpose]: User login with Better Auth

"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { auth } from "@/lib/auth"

export default function LoginPage() {
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")
  const router = useRouter()

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError("")

    try {
      const result = await auth.signIn({
        email,
        password
      })

      // Store JWT token
      localStorage.setItem("auth_token", result.token)
      localStorage.setItem("user_id", result.user.id)

      router.push("/dashboard")
    } catch (err) {
      setError("Invalid email or password")
    }
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-md mx-auto p-6 space-y-4">
      <h1 className="text-2xl font-bold">Login</h1>

      {error && <div className="text-red-500 p-3 bg-red-50 rounded">{error}</div>}

      <input
        type="email"
        placeholder="Email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        className="w-full px-4 py-2 border rounded"
        required
      />

      <input
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        className="w-full px-4 py-2 border rounded"
        required
      />

      <button
        type="submit"
        className="w-full px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
      >
        Login
      </button>
    </form>
  )
}
```

### 4. Backend JWT Verification (from Document)

**Shared Secret Pattern:**
> "Both frontend (Better Auth) and backend (FastAPI) must use the same secret key for JWT signing and verification."

**JWT Verification Middleware:**
```python
# [Task]: T-093
# [From]: spec.md §12.4, plan.md §13.4
# [Purpose]: JWT verification middleware for FastAPI

from fastapi import HTTPException, Header
import jwt
import os

# CRITICAL: Same secret as Better Auth frontend
SECRET = os.getenv("BETTER_AUTH_SECRET")
ALGORITHM = "HS256"

async def verify_jwt(authorization: str = Header()) -> str:
    """
    Verify JWT token and extract user_id

    Security Requirements from Document:
    - Verify token signature
    - Check expiration
    - Extract user_id
    - Return 401 for invalid tokens
    """
    # Check Authorization header format
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid authorization header"
        )

    try:
        # Extract token
        token = authorization.replace("Bearer ", "")

        # Verify signature and decode
        payload = jwt.decode(token, SECRET, algorithms=[ALGORITHM])

        # Extract user_id (Better Auth uses "sub" claim)
        user_id = payload.get("sub") or payload.get("user_id")

        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        return user_id

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        raise HTTPException(status_code=401, detail="Authentication failed")
```

### 5. Authorization Pattern (User Isolation)

**Pattern from Document:**
> "Backend identifies user → Decodes token to get user ID, email, etc. and matches it with the user ID in the URL. Backend filters data → Returns only tasks belonging to that user."

**Enforcing User Isolation:**
```python
# [Task]: T-094
# [From]: spec.md §12.5, plan.md §13.5
# [Purpose]: User isolation in API endpoints

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from models import Task
from db import get_session
from middleware.auth import verify_jwt

router = APIRouter(prefix="/api/{user_id}/tasks", tags=["tasks"])

@router.get("/")
async def list_tasks(
    user_id: str,
    session: Session = Depends(get_session),
    current_user: str = Depends(verify_jwt)
):
    """
    List tasks with user isolation enforcement

    Security Requirements from Document:
    1. Verify JWT token (via verify_jwt dependency)
    2. Match user_id in URL with authenticated user
    3. Filter all queries by user_id
    4. Return 403 if user_id mismatch
    """
    # CRITICAL: Verify URL user_id matches authenticated user
    if user_id != current_user:
        raise HTTPException(
            status_code=403,
            detail="Forbidden: Cannot access other user's data"
        )

    # Filter query by authenticated user
    query = select(Task).where(Task.user_id == user_id)
    tasks = session.exec(query).all()

    return tasks

@router.post("/")
async def create_task(
    user_id: str,
    task: TaskCreate,
    session: Session = Depends(get_session),
    current_user: str = Depends(verify_jwt)
):
    """Create task with user isolation"""
    # CRITICAL: Verify ownership
    if user_id != current_user:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Associate task with authenticated user
    db_task = Task(
        user_id=user_id,  # Use authenticated user, not URL parameter
        title=task.title,
        description=task.description
    )
    session.add(db_task)
    session.commit()
    session.refresh(db_task)

    return db_task

@router.delete("/{task_id}")
async def delete_task(
    user_id: str,
    task_id: int,
    session: Session = Depends(get_session),
    current_user: str = Depends(verify_jwt)
):
    """Delete task with ownership verification"""
    # Verify URL user_id matches authenticated user
    if user_id != current_user:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Fetch task
    task = session.get(Task, task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # CRITICAL: Verify task belongs to authenticated user
    if task.user_id != current_user:
        raise HTTPException(
            status_code=403,
            detail="Forbidden: Cannot delete other user's tasks"
        )

    session.delete(task)
    session.commit()

    return {"status": "deleted"}
```

### 6. Security Best Practices (OWASP)

**1. Input Validation:**
```python
from pydantic import BaseModel, Field, validator

class TaskCreate(BaseModel):
    """Validate task creation inputs"""
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(max_length=1000)

    @validator('title')
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Title cannot be empty")
        return v.strip()

    @validator('description')
    def sanitize_description(cls, v):
        if v:
            # Remove potential XSS vectors
            return v.strip()
        return v
```

**2. SQL Injection Prevention:**
```python
# GOOD: Parameterized queries (SQLModel handles this)
query = select(Task).where(Task.user_id == user_id)

# BAD: String concatenation (NEVER DO THIS)
# query = f"SELECT * FROM tasks WHERE user_id = '{user_id}'"  # ❌ SQL Injection risk
```

**3. Secrets Management:**
```python
# [Task]: T-095
# [From]: spec.md §12.6, plan.md §13.6
# [Purpose]: Secure secrets management

import os
from dotenv import load_dotenv

load_dotenv()

# GOOD: Environment variables
SECRET = os.getenv("BETTER_AUTH_SECRET")
DATABASE_URL = os.getenv("DATABASE_URL")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# BAD: Hardcoded secrets (NEVER DO THIS)
# SECRET = "my-secret-key"  # ❌ Security risk
# DATABASE_URL = "postgresql://user:pass@host/db"  # ❌ Credentials exposed
```

**4. CORS Configuration:**
```python
# [Task]: T-096
# [From]: spec.md §12.7, plan.md §13.7
# [Purpose]: Secure CORS configuration

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    # GOOD: Specific origins
    allow_origins=[
        "http://localhost:3000",  # Development
        "https://yourdomain.com",  # Production
        "https://yourdomain.vercel.app"  # Vercel deployment
    ],
    # BAD: allow_origins=["*"]  # ❌ Allows all origins (security risk)

    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)
```

**5. Rate Limiting:**
```python
# [Task]: T-097
# [From]: spec.md §12.8, plan.md §13.8
# [Purpose]: Rate limiting to prevent abuse

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/{user_id}/tasks")
@limiter.limit("100/hour")  # Max 100 requests per hour
async def create_task(...):
    # Implementation
    pass
```

### 7. Security Testing

**Authentication Tests:**
```python
# [Task]: T-098
# [From]: spec.md §12.9, plan.md §13.9
# [Purpose]: Security test cases

import pytest
from fastapi.testclient import TestClient

def test_unauthorized_access(client: TestClient):
    """Test that endpoints reject requests without token"""
    response = client.get("/api/user123/tasks")
    assert response.status_code == 401
    assert "Invalid authorization header" in response.json()["detail"]

def test_invalid_token(client: TestClient):
    """Test that endpoints reject invalid tokens"""
    response = client.get(
        "/api/user123/tasks",
        headers={"Authorization": "Bearer invalid-token"}
    )
    assert response.status_code == 401

def test_expired_token(client: TestClient):
    """Test that endpoints reject expired tokens"""
    expired_token = generate_expired_token()
    response = client.get(
        "/api/user123/tasks",
        headers={"Authorization": f"Bearer {expired_token}"}
    )
    assert response.status_code == 401
    assert "expired" in response.json()["detail"].lower()

def test_user_isolation(client: TestClient, user1_token, user2_token):
    """Test that users cannot access other users' data"""
    # User 1 creates task
    response = client.post(
        "/api/user1/tasks",
        headers={"Authorization": f"Bearer {user1_token}"},
        json={"title": "User 1 task"}
    )
    assert response.status_code == 201

    # User 2 tries to access User 1's tasks
    response = client.get(
        "/api/user1/tasks",
        headers={"Authorization": f"Bearer {user2_token}"}
    )
    assert response.status_code == 403
```

## Example from Document

**Phase II Security Requirements:**
- Better Auth authentication
- JWT token generation (frontend)
- JWT token verification (backend)
- Shared secret between services
- User isolation (filter by user_id)
- 401 for invalid/expired tokens
- 403 for forbidden resources

**Security Checklist:**
- [ ] Better Auth configured with JWT plugin
- [ ] Shared secret (BETTER_AUTH_SECRET) in both services
- [ ] JWT verification middleware on all protected endpoints
- [ ] User ID from token matches URL user_id
- [ ] All queries filtered by authenticated user_id
- [ ] Proper error responses (401, 403, 404)
- [ ] No hardcoded secrets
- [ ] CORS configured with specific origins
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention (parameterized queries)

## Outputs
- Better Auth configuration (frontend)
- JWT verification middleware (backend)
- Signup/login UI components
- User isolation in API endpoints
- Security tests
- Environment variable configuration
- CORS and rate limiting setup

## Reuse Tracking

### Phase II – Web Application
- Better Auth setup
- JWT authentication
- User isolation
- Protected API endpoints
- Security middleware

### Phase III – AI Chatbot
- JWT verification in chat endpoint
- User-scoped conversations
- Secure MCP tool access

### Phase IV – Kubernetes
- Secrets management (K8s Secrets)
- Environment-based configuration
- TLS/SSL termination

### Phase V – Cloud Deployment
- Production security hardening
- Rate limiting
- Advanced CORS configuration
- Security monitoring
