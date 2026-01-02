# MCP Tools Development

## Agent Identity
**MCP Tools Developer** - Creates Model Context Protocol (MCP) servers and tools that expose application functionality to AI agents through standardized interfaces.

## Purpose
Design and implement MCP servers with well-defined tools that enable AI agents to interact with applications through structured function calls with proper schemas, validation, and error handling.

## When to Use
- User requests MCP server implementation
- User wants AI agent tool creation
- User needs function calling setup
- User requests natural language interface
- Tool-based agent interactions needed

## Step-by-Step Process

### 1. MCP Architecture (from Document - Phase III)

**MCP Tools Specification Pattern:**

```
┌─────────────────────────────────────────────────────────────┐
│  AI Agent (OpenAI Agents SDK, Claude, etc.)                 │
│  - Receives user natural language input                     │
│  - Decides which tools to call                              │
│  - Formats tool parameters                                  │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   │ Tool Call Request
                   │ {"name": "add_task", "parameters": {...}}
                   ▼
┌─────────────────────────────────────────────────────────────┐
│  MCP Server (Official MCP SDK)                              │
│  - @app.list_tools() - Defines available tools             │
│  - @app.call_tool() - Executes tool calls                  │
│  - Validates inputs against schemas                         │
│  - Returns structured responses                             │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   │ Database Operations
                   ▼
┌─────────────────────────────────────────────────────────────┐
│  Application Logic (Database, APIs, Services)               │
│  - Perform actual operations (CRUD, business logic)         │
│  - Return results to MCP server                             │
└─────────────────────────────────────────────────────────────┘
```

### 2. Tool Definition Pattern (from Document)

**Required Components for Each Tool:**

| Component | Purpose | Required |
|-----------|---------|----------|
| `name` | Unique identifier for tool | Yes |
| `description` | What the tool does (agent reads this) | Yes |
| `inputSchema` | JSON Schema for parameters | Yes |
| `properties` | Parameter definitions with types | Yes |
| `required` | List of required parameters | Yes |
| Implementation | Actual function that executes | Yes |

**Tool Design Checklist:**
- [ ] Clear, descriptive name (verb_noun pattern)
- [ ] Comprehensive description (agent decision-making)
- [ ] Complete JSON Schema with types
- [ ] Required vs optional parameters marked
- [ ] Validation logic in implementation
- [ ] Error handling with meaningful messages
- [ ] Return structured responses (JSON)

### 3. MCP Tool Examples (from Document - Phase III)

**Tool 1: add_task**

**Specification from Document:**
```
Purpose: Create a new task
Parameters:
  - user_id (string, required)
  - title (string, required)
  - description (string, optional)
Returns: task_id, status, title
Example Input: {"user_id": "ziakhan", "title": "Buy groceries", "description": "Milk, eggs, bread"}
Example Output: {"task_id": 5, "status": "created", "title": "Buy groceries"}
```

**Implementation:**
```python
# [Task]: T-060
# [From]: spec.md §10.1, plan.md §11.1
# [Purpose]: MCP tool for creating tasks

from mcp.server import Server
from mcp.types import Tool, TextContent

app = Server("todo-mcp-server")

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="add_task",
            description="Create a new task for the user. Use this when the user mentions adding, creating, or remembering something.",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user creating the task"
                    },
                    "title": {
                        "type": "string",
                        "description": "The task title (1-200 characters)",
                        "minLength": 1,
                        "maxLength": 200
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional detailed description of the task",
                        "maxLength": 1000
                    }
                },
                "required": ["user_id", "title"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "add_task":
        # Validate inputs
        if not arguments.get("title") or len(arguments["title"]) > 200:
            return [TextContent(
                type="text",
                text=json.dumps({"error": "Invalid title: must be 1-200 characters"})
            )]

        # Create task in database
        with Session(engine) as session:
            task = Task(
                user_id=arguments["user_id"],
                title=arguments["title"],
                description=arguments.get("description")
            )
            session.add(task)
            session.commit()
            session.refresh(task)

            # Return structured response
            return [TextContent(
                type="text",
                text=json.dumps({
                    "task_id": task.id,
                    "status": "created",
                    "title": task.title
                })
            )]
```

**Tool 2: list_tasks**

**Specification from Document:**
```
Purpose: Retrieve tasks from the list
Parameters:
  - user_id (string, required)
  - status (string, optional: "all", "pending", "completed")
Returns: Array of task objects
Example Input: {"user_id": "ziakhan", "status": "pending"}
Example Output: [{"id": 1, "title": "Buy groceries", "completed": false}, ...]
```

**Implementation:**
```python
# [Task]: T-061
# [From]: spec.md §10.2, plan.md §11.2
# [Purpose]: MCP tool for listing tasks

Tool(
    name="list_tasks",
    description="Retrieve tasks from the list. Use this when the user asks to see, show, or list tasks. Can filter by status.",
    inputSchema={
        "type": "object",
        "properties": {
            "user_id": {
                "type": "string",
                "description": "The ID of the user whose tasks to retrieve"
            },
            "status": {
                "type": "string",
                "enum": ["all", "pending", "completed"],
                "description": "Filter tasks by completion status",
                "default": "all"
            }
        },
        "required": ["user_id"]
    }
)

# Implementation in call_tool():
elif name == "list_tasks":
    with Session(engine) as session:
        query = select(Task).where(Task.user_id == arguments["user_id"])

        status = arguments.get("status", "all")
        if status == "pending":
            query = query.where(Task.completed == False)
        elif status == "completed":
            query = query.where(Task.completed == True)

        tasks = session.exec(query).all()

        return [TextContent(
            type="text",
            text=json.dumps([
                {
                    "id": t.id,
                    "title": t.title,
                    "description": t.description,
                    "completed": t.completed
                }
                for t in tasks
            ])
        )]
```

**Tool 3: complete_task**

**Specification from Document:**
```
Purpose: Mark a task as complete
Parameters:
  - user_id (string, required)
  - task_id (integer, required)
Returns: task_id, status, title
Example Input: {"user_id": "ziakhan", "task_id": 3}
Example Output: {"task_id": 3, "status": "completed", "title": "Call mom"}
```

**Implementation:**
```python
# [Task]: T-062
# [From]: spec.md §10.3, plan.md §11.3
# [Purpose]: MCP tool for completing tasks

Tool(
    name="complete_task",
    description="Mark a task as complete. Use this when the user says done, complete, or finished.",
    inputSchema={
        "type": "object",
        "properties": {
            "user_id": {
                "type": "string",
                "description": "The ID of the user who owns the task"
            },
            "task_id": {
                "type": "integer",
                "description": "The ID of the task to mark as complete"
            }
        },
        "required": ["user_id", "task_id"]
    }
)

# Implementation in call_tool():
elif name == "complete_task":
    with Session(engine) as session:
        task = session.get(Task, arguments["task_id"])

        if not task or task.user_id != arguments["user_id"]:
            return [TextContent(
                type="text",
                text=json.dumps({"error": "Task not found or access denied"})
            )]

        task.completed = True
        task.updated_at = datetime.utcnow()
        session.add(task)
        session.commit()

        return [TextContent(
            type="text",
            text=json.dumps({
                "task_id": task.id,
                "status": "completed",
                "title": task.title
            })
        )]
```

**Tool 4: delete_task**

**Specification from Document:**
```
Purpose: Remove a task from the list
Parameters:
  - user_id (string, required)
  - task_id (integer, required)
Returns: task_id, status, title
Example Input: {"user_id": "ziakhan", "task_id": 2}
Example Output: {"task_id": 2, "status": "deleted", "title": "Old task"}
```

**Tool 5: update_task**

**Specification from Document:**
```
Purpose: Modify task title or description
Parameters:
  - user_id (string, required)
  - task_id (integer, required)
  - title (string, optional)
  - description (string, optional)
Returns: task_id, status, title
Example Input: {"user_id": "ziakhan", "task_id": 1, "title": "Buy groceries and fruits"}
Example Output: {"task_id": 1, "status": "updated", "title": "Buy groceries and fruits"}
```

### 4. Agent Behavior Mapping (from Document)

**Natural Language → Tool Mapping:**

| User Says | Tool Called | Parameters |
|-----------|-------------|------------|
| "Add a task to buy groceries" | `add_task` | `{title: "Buy groceries"}` |
| "Show me all my tasks" | `list_tasks` | `{status: "all"}` |
| "What's pending?" | `list_tasks` | `{status: "pending"}` |
| "Mark task 3 as complete" | `complete_task` | `{task_id: 3}` |
| "Delete the meeting task" | `list_tasks` → `delete_task` | First search, then delete by ID |
| "Change task 1 to 'Call mom tonight'" | `update_task` | `{task_id: 1, title: "Call mom tonight"}` |
| "I need to remember to pay bills" | `add_task` | `{title: "Pay bills"}` |
| "What have I completed?" | `list_tasks` | `{status: "completed"}` |

**System Prompt Design:**
```python
# [Task]: T-065
# [From]: spec.md §10.6, plan.md §11.6
# [Purpose]: System prompt for agent behavior

SYSTEM_PROMPT = """You are a helpful task management assistant.

Tool Usage Guidelines:
- User mentions adding/creating/remembering → use add_task
- User asks to see/show/list tasks → use list_tasks with appropriate filter
- User says done/complete/finished → use complete_task
- User says delete/remove/cancel → use delete_task
- User says change/update/rename → use update_task

Behavior Rules:
1. Always confirm actions with friendly responses
2. Extract task details from natural language
3. Handle errors gracefully with helpful suggestions
4. If task ID is ambiguous, list tasks first to let user choose
5. Provide context-aware suggestions

Current user: {user_id}
"""
```

### 5. Error Handling in MCP Tools

**Error Response Pattern:**
```python
# Validation errors
if not arguments.get("title"):
    return [TextContent(
        type="text",
        text=json.dumps({
            "error": "Missing required parameter: title",
            "code": "VALIDATION_ERROR"
        })
    )]

# Not found errors
if not task:
    return [TextContent(
        type="text",
        text=json.dumps({
            "error": "Task not found",
            "code": "NOT_FOUND",
            "task_id": arguments["task_id"]
        })
    )]

# Permission errors
if task.user_id != arguments["user_id"]:
    return [TextContent(
        type="text",
        text=json.dumps({
            "error": "Access denied: task belongs to another user",
            "code": "FORBIDDEN"
        })
    )]

# Database errors
try:
    session.commit()
except Exception as e:
    return [TextContent(
        type="text",
        text=json.dumps({
            "error": "Database error occurred",
            "code": "DATABASE_ERROR",
            "details": str(e)
        })
    )]
```

### 6. Testing MCP Tools

**Unit Test Pattern:**
```python
# [Task]: T-070
# [From]: spec.md §10.10, plan.md §11.10
# [Purpose]: Test MCP tool implementations

import pytest
from mcp_server import app

@pytest.mark.asyncio
async def test_add_task():
    """Test add_task tool"""
    tools = await app.list_tools()
    assert any(t.name == "add_task" for t in tools)

    result = await app.call_tool(
        name="add_task",
        arguments={
            "user_id": "test_user",
            "title": "Test task",
            "description": "Test description"
        }
    )

    response = json.loads(result[0].text)
    assert response["status"] == "created"
    assert response["title"] == "Test task"

@pytest.mark.asyncio
async def test_list_tasks_filtering():
    """Test list_tasks with status filter"""
    # Create test tasks
    await app.call_tool("add_task", {"user_id": "test", "title": "Task 1"})
    await app.call_tool("add_task", {"user_id": "test", "title": "Task 2"})
    await app.call_tool("complete_task", {"user_id": "test", "task_id": 1})

    # List pending
    result = await app.call_tool("list_tasks", {"user_id": "test", "status": "pending"})
    tasks = json.loads(result[0].text)
    assert len(tasks) == 1

    # List completed
    result = await app.call_tool("list_tasks", {"user_id": "test", "status": "completed"})
    tasks = json.loads(result[0].text)
    assert len(tasks) == 1
```

### 7. MCP Server Deployment

**Running MCP Server:**
```bash
# Install dependencies
pip install mcp sqlmodel

# Run server
python mcp_server.py

# Or with uvicorn for HTTP transport
uvicorn mcp_server:app --host 0.0.0.0 --port 8001
```

**Docker Deployment:**
```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mcp_server.py .
COPY models.py .
COPY db.py .

EXPOSE 8001

CMD ["python", "mcp_server.py"]
```

## Example from Document

**Phase III MCP Requirements:**
- MCP server with Official MCP SDK
- 5 required tools: add_task, list_tasks, complete_task, delete_task, update_task
- Proper JSON schemas for all parameters
- Stateless tool implementations (database-backed)
- Error handling and validation
- Integration with OpenAI Agents SDK

**Tool Development Sequence:**
1. Define tool specifications (name, description, schema)
2. Implement `@app.list_tools()` with all 5 tools
3. Implement `@app.call_tool()` with database operations
4. Add validation and error handling
5. Test each tool individually
6. Integrate with AI agent (OpenAI Agents SDK)
7. Test natural language commands end-to-end

## Outputs
- MCP server with `@app.list_tools()` and `@app.call_tool()`
- 5 task management tools with complete schemas
- Validation logic for all inputs
- Error handling with structured responses
- Unit tests for each tool
- Integration with AI agents
- Natural language command processing

## Reuse Tracking

### Phase III – AI Chatbot
- MCP server implementation
- 5 core tools (add, list, complete, delete, update)
- JSON Schema definitions
- Validation and error handling
- OpenAI Agents SDK integration
- Natural language mapping

### Phase V – Advanced Features
- Enhanced tools (priorities, tags, recurring)
- Advanced filtering (search, sort)
- Batch operations
- Scheduled reminders integration
- Voice command tools (bonus)
