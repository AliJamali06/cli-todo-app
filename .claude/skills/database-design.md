# Database Design & Schema Management

## Agent Identity
**Database Design Specialist** - Designs normalized database schemas, manages migrations, and implements data models using SQLModel ORM with Neon Serverless PostgreSQL.

## Purpose
Create scalable, normalized database schemas that support application requirements, ensure data integrity, and enable efficient querying with proper indexes and relationships.

## When to Use
- User requests database schema design
- User needs data model implementation
- User wants database migration
- User requests schema modifications
- Database architecture decisions needed

## Step-by-Step Process

### 1. Database Schema Design Principles

**Normalization Checklist:**
- [ ] No redundant data (DRY principle)
- [ ] Atomic values (1NF)
- [ ] No partial dependencies (2NF)
- [ ] No transitive dependencies (3NF)
- [ ] Proper foreign key relationships
- [ ] Indexes on frequently queried columns

**Schema Design Process:**
1. Identify entities from requirements
2. Define attributes for each entity
3. Establish relationships (one-to-many, many-to-many)
4. Add constraints (unique, not null, foreign keys)
5. Create indexes for performance
6. Plan for scalability (partitioning, archiving)

### 2. SQLModel Schema Pattern (from Document)

**Base Model with Common Fields:**
```python
# [Task]: T-075
# [From]: spec.md §11.1, plan.md §12.1
# [Purpose]: Base model with timestamps and soft delete

from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class BaseModel(SQLModel):
    """Base model with common fields"""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = Field(default=None)  # Soft delete

    class Config:
        # Auto-update updated_at on modification
        @staticmethod
        def on_update():
            return {"updated_at": datetime.utcnow()}
```

### 3. Entity Schemas (from Document - Phase II)

**User Entity (Managed by Better Auth):**
```python
# [Task]: T-076
# [From]: spec.md §11.2, plan.md §12.2
# [Purpose]: User entity (Better Auth managed)

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

class User(SQLModel, table=True):
    """
    User entity managed by Better Auth
    Defined here for foreign key relationships
    """
    __tablename__ = "users"

    id: str = Field(primary_key=True)
    email: str = Field(unique=True, index=True)
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    tasks: List["Task"] = Relationship(back_populates="user")
    conversations: List["Conversation"] = Relationship(back_populates="user")
```

**Task Entity (Core Application Data):**
```python
# [Task]: T-077
# [From]: spec.md §11.3, plan.md §12.3
# [Purpose]: Task entity with user ownership

class Task(SQLModel, table=True):
    """
    Task entity with complete feature set
    Phase II: Basic fields
    Phase V: Advanced fields (priority, tags, recurring, due_date)
    """
    __tablename__ = "tasks"

    # Primary key
    id: Optional[int] = Field(default=None, primary_key=True)

    # Foreign keys
    user_id: str = Field(foreign_key="users.id", index=True)

    # Basic fields (Phase II)
    title: str = Field(max_length=200, index=True)  # Index for search
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False, index=True)  # Index for filtering

    # Advanced fields (Phase V)
    priority: Optional[str] = Field(default="medium")  # "low", "medium", "high"
    tags: Optional[str] = Field(default=None)  # JSON array as string
    due_date: Optional[datetime] = Field(default=None, index=True)
    reminder_at: Optional[datetime] = Field(default=None, index=True)

    # Recurring task fields (Phase V)
    is_recurring: bool = Field(default=False)
    recurrence_pattern: Optional[str] = Field(default=None)  # "daily", "weekly", "monthly"
    recurrence_interval: Optional[int] = Field(default=None)  # Every N days/weeks/months
    next_occurrence: Optional[datetime] = Field(default=None)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = Field(default=None)  # Soft delete

    # Relationships
    user: User = Relationship(back_populates="tasks")

    # Indexes (composite)
    class Config:
        indexes = [
            # Composite index for user's pending tasks
            {"fields": ["user_id", "completed"], "name": "idx_user_completed"},
            # Composite index for user's tasks by priority
            {"fields": ["user_id", "priority"], "name": "idx_user_priority"},
            # Index for recurring task processing
            {"fields": ["is_recurring", "next_occurrence"], "name": "idx_recurring"}
        ]
```

**Conversation Entity (Phase III - AI Chatbot):**
```python
# [Task]: T-078
# [From]: spec.md §11.4, plan.md §12.4
# [Purpose]: Conversation state persistence

class Conversation(SQLModel, table=True):
    """
    Conversation entity for chatbot
    Stores conversation metadata
    """
    __tablename__ = "conversations"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="conversations")
    messages: List["Message"] = Relationship(back_populates="conversation")
```

**Message Entity (Phase III - AI Chatbot):**
```python
# [Task]: T-079
# [From]: spec.md §11.5, plan.md §12.5
# [Purpose]: Conversation message storage

class Message(SQLModel, table=True):
    """
    Message entity for conversation history
    Stores individual messages in a conversation
    """
    __tablename__ = "messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversations.id", index=True)
    role: str = Field()  # "user" or "assistant"
    content: str = Field()
    tool_calls: Optional[str] = Field(default=None)  # JSON string of tool calls
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

    # Relationships
    conversation: Conversation = Relationship(back_populates="messages")

    class Config:
        indexes = [
            # Index for fetching conversation history in order
            {"fields": ["conversation_id", "created_at"], "name": "idx_conv_messages"}
        ]
```

### 4. Database Schema Diagram (from Document)

**Phase II Schema:**
```
┌─────────────────────────┐
│  users                  │
├─────────────────────────┤
│ id (PK, string)         │◄─┐
│ email (unique)          │  │
│ name                    │  │
│ created_at              │  │
└─────────────────────────┘  │
                             │
                             │ 1:N
                             │
┌─────────────────────────┐  │
│  tasks                  │  │
├─────────────────────────┤  │
│ id (PK, int)            │  │
│ user_id (FK)            │──┘
│ title                   │
│ description             │
│ completed               │
│ created_at              │
│ updated_at              │
└─────────────────────────┘
```

**Phase III Schema (Add Conversations):**
```
┌─────────────────────────┐
│  users                  │
├─────────────────────────┤
│ id (PK, string)         │◄─┐
│ email (unique)          │  │
│ name                    │  │
│ created_at              │  │
└─────────────────────────┘  │
        ▲                     │
        │                     │
        │ 1:N                 │ 1:N
        │                     │
┌─────────────────────────┐  │
│  conversations          │  │
├─────────────────────────┤  │
│ id (PK, int)            │  │
│ user_id (FK)            │──┘
│ created_at              │
│ updated_at              │
└─────────────────────────┘
        ▲
        │
        │ 1:N
        │
┌─────────────────────────┐
│  messages               │
├─────────────────────────┤
│ id (PK, int)            │
│ conversation_id (FK)    │──┘
│ role                    │
│ content                 │
│ tool_calls (JSON)       │
│ created_at              │
└─────────────────────────┘
```

### 5. Neon PostgreSQL Connection (from Document)

**Database Connection Setup:**
```python
# [Task]: T-080
# [From]: spec.md §11.6, plan.md §12.6
# [Purpose]: Neon PostgreSQL connection

from sqlmodel import create_engine, Session, SQLModel
import os

# Get Neon connection string from environment
DATABASE_URL = os.getenv("DATABASE_URL")
# Example: postgresql://user:password@ep-cool-darkness-123456.us-east-2.aws.neon.tech/neondb

engine = create_engine(
    DATABASE_URL,
    echo=True,  # SQL logging in development
    pool_size=5,  # Connection pool size
    max_overflow=10,  # Max connections beyond pool_size
    pool_pre_ping=True,  # Verify connections before use
    pool_recycle=3600  # Recycle connections after 1 hour
)

def create_db_and_tables():
    """Initialize database schema"""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Dependency for FastAPI routes"""
    with Session(engine) as session:
        yield session
```

**Environment Variables:**
```bash
# .env
DATABASE_URL=postgresql://user:password@ep-cool-darkness-123456.us-east-2.aws.neon.tech/neondb?sslmode=require
```

### 6. Database Migrations with Alembic

**Setup Alembic:**
```bash
# Install
pip install alembic

# Initialize
alembic init alembic

# Configure alembic.ini
# Set: sqlalchemy.url = postgresql://...
```

**Migration Pattern:**
```python
# [Task]: T-081
# [From]: spec.md §11.7, plan.md §12.7
# [Purpose]: Database migration script

# alembic/versions/001_add_priority_to_tasks.py

from alembic import op
import sqlalchemy as sa

# Revision identifiers
revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    """Add priority, tags, and recurring fields to tasks"""
    op.add_column('tasks', sa.Column('priority', sa.String(), nullable=True))
    op.add_column('tasks', sa.Column('tags', sa.String(), nullable=True))
    op.add_column('tasks', sa.Column('due_date', sa.DateTime(), nullable=True))
    op.add_column('tasks', sa.Column('reminder_at', sa.DateTime(), nullable=True))
    op.add_column('tasks', sa.Column('is_recurring', sa.Boolean(), server_default='false'))
    op.add_column('tasks', sa.Column('recurrence_pattern', sa.String(), nullable=True))
    op.add_column('tasks', sa.Column('recurrence_interval', sa.Integer(), nullable=True))
    op.add_column('tasks', sa.Column('next_occurrence', sa.DateTime(), nullable=True))

    # Create indexes
    op.create_index('idx_tasks_due_date', 'tasks', ['due_date'])
    op.create_index('idx_tasks_priority', 'tasks', ['user_id', 'priority'])

def downgrade():
    """Remove advanced fields"""
    op.drop_index('idx_tasks_priority')
    op.drop_index('idx_tasks_due_date')
    op.drop_column('tasks', 'next_occurrence')
    op.drop_column('tasks', 'recurrence_interval')
    op.drop_column('tasks', 'recurrence_pattern')
    op.drop_column('tasks', 'is_recurring')
    op.drop_column('tasks', 'reminder_at')
    op.drop_column('tasks', 'due_date')
    op.drop_column('tasks', 'tags')
    op.drop_column('tasks', 'priority')
```

**Running Migrations:**
```bash
# Generate migration
alembic revision --autogenerate -m "Add priority to tasks"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

### 7. Index Strategy

**Index Design Principles:**
- Index foreign keys (user_id, conversation_id)
- Index frequently filtered columns (completed, priority)
- Index sort columns (created_at, due_date)
- Composite indexes for common queries (user_id + completed)
- Avoid over-indexing (slows writes)

**Common Query Patterns:**
```python
# Query 1: User's pending tasks
# Index: (user_id, completed)
query = select(Task).where(
    Task.user_id == user_id,
    Task.completed == False
)

# Query 2: User's high priority tasks
# Index: (user_id, priority)
query = select(Task).where(
    Task.user_id == user_id,
    Task.priority == "high"
)

# Query 3: Tasks due soon
# Index: (due_date)
query = select(Task).where(
    Task.due_date.between(now, tomorrow)
)

# Query 4: Conversation history
# Index: (conversation_id, created_at)
query = select(Message).where(
    Message.conversation_id == conv_id
).order_by(Message.created_at)
```

### 8. Data Integrity Constraints

**Constraint Types:**
```python
class Task(SQLModel, table=True):
    # NOT NULL constraints
    title: str = Field()  # Required

    # UNIQUE constraints
    email: str = Field(unique=True)

    # CHECK constraints
    priority: str = Field(
        sa_column=Column(
            String,
            CheckConstraint("priority IN ('low', 'medium', 'high')")
        )
    )

    # FOREIGN KEY constraints
    user_id: str = Field(foreign_key="users.id", ondelete="CASCADE")

    # DEFAULT values
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

### 9. Query Optimization

**Efficient Query Patterns:**
```python
# Use select() instead of query()
from sqlmodel import select, Session

# Good: Specific columns
query = select(Task.id, Task.title).where(Task.user_id == user_id)

# Good: Limit results
query = select(Task).where(Task.user_id == user_id).limit(50)

# Good: Use indexes
query = select(Task).where(
    Task.user_id == user_id,  # Indexed
    Task.completed == False   # Indexed
).order_by(Task.created_at.desc())

# Bad: Select all without limit
query = select(Task)  # Returns entire table

# Bad: Filter on unindexed column
query = select(Task).where(Task.description.contains("grocery"))

# Good: Eager loading (avoid N+1)
query = select(User).options(selectinload(User.tasks))
```

### 10. Backup and Recovery Strategy

**Neon Serverless Backups:**
- Automatic point-in-time recovery (PITR)
- Configurable retention (7-30 days)
- Instant restore to any point in time
- Branch-based development (copy production data)

**Manual Backup:**
```bash
# Export database
pg_dump $DATABASE_URL > backup.sql

# Restore database
psql $DATABASE_URL < backup.sql
```

## Example from Document

**Phase II Schema Requirements:**
- User table (Better Auth managed)
- Task table with user ownership
- Foreign key relationships
- Indexes for performance
- Neon PostgreSQL connection

**Phase III Schema Additions:**
- Conversation table
- Message table
- Conversation history support
- Stateless conversation retrieval

**Phase V Schema Enhancements:**
- Priority field
- Tags field (JSON array)
- Due date and reminders
- Recurring task fields
- Advanced indexes

## Outputs
- SQLModel entity definitions
- Database migrations (Alembic)
- Index strategy
- Foreign key relationships
- Constraint definitions
- Connection pooling configuration
- Query optimization patterns

## Reuse Tracking

### Phase I – Console App
- In-memory data (no database)

### Phase II – Web Application
- User and Task tables
- Neon PostgreSQL connection
- Basic indexes
- SQLModel ORM

### Phase III – AI Chatbot
- Conversation and Message tables
- Conversation history queries
- Stateless retrieval patterns

### Phase IV – Kubernetes
- Environment-based connection
- Connection pooling
- Health checks

### Phase V – Advanced Features
- Priority and tags fields
- Due dates and reminders
- Recurring task fields
- Advanced indexes
- Complex query patterns
