# AI Integration with OpenAI Agents SDK & MCP

## Agent Identity
**AI Integration Specialist** - Implements conversational AI interfaces using OpenAI ChatKit, Agents SDK, and Model Context Protocol (MCP) servers for tool-based agent interactions.

## Purpose
Build AI-powered conversational interfaces that manage application functionality through natural language, with stateless architecture and database-persisted conversation history.

## When to Use
- User requests chatbot implementation
- User wants natural language interface
- User needs AI agent with tool calling
- User requests MCP server setup
- Conversational AI architecture needed

## Step-by-Step Process

### 1. Architecture Overview (from Document - Phase III)

```
┌─────────────────┐     ┌────────────────────────────────────────┐
│  OpenAI ChatKit │────▶│  Backend Chat Endpoint                 │
│  (Frontend UI)  │     │  POST /api/{user_id}/chat              │
└─────────────────┘     │                                        │
                        │  1. Fetch conversation history from DB │
                        │  2. Build message array for agent       │
                        │  3. Run OpenAI Agent with MCP tools     │
                        │  4. Store messages in DB                │
                        │  5. Return response                     │
                        └──────────────┬─────────────────────────┘
                                       │
                        ┌──────────────▼─────────────────────────┐
                        │  MCP Server (Official MCP SDK)         │
                        │                                        │
                        │  Tools:                                │
                        │  - add_task                            │
                        │  - list_tasks                          │
                        │  - complete_task                       │
                        │  - delete_task                         │
                        │  - update_task                         │
                        └──────────────┬─────────────────────────┘
                                       │
                        ┌──────────────▼─────────────────────────┐
                        │  Database (Neon PostgreSQL)            │
                        │  - tasks table                         │
                        │  - conversations table                 │
                        │  - messages table                      │
                        └────────────────────────────────────────┘
```

**Key Principle: STATELESS**
- Server holds NO conversation state in memory
- Every request fetches history from database
- Ready for horizontal scaling

### 2. Database Schema for Conversations

**models.py:**
```python
# [Task]: T-020
# [From]: spec.md §5.1, plan.md §6.1
# [Purpose]: Conversation state persistence

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

class Conversation(SQLModel, table=True):
    """Stores conversation metadata"""
    __tablename__ = "conversations"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    messages: List["Message"] = Relationship(back_populates="conversation")

class Message(SQLModel, table=True):
    """Stores individual messages in a conversation"""
    __tablename__ = "messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversations.id", index=True)
    role: str = Field()  # "user" or "assistant"
    content: str = Field()
    tool_calls: Optional[str] = Field(default=None)  # JSON string
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    conversation: Conversation = Relationship(back_populates="messages")
```

### 3. MCP Server Implementation (Official MCP SDK)

**Pattern from Document - MCP Tools Specification:**

**mcp_server.py:**
```python
# [Task]: T-021
# [From]: spec.md §5.2, plan.md §6.2
# [Purpose]: MCP server with task management tools

from mcp.server import Server
from mcp.types import Tool, TextContent
from sqlmodel import Session, select
from models import Task
from db import engine
import json

app = Server("todo-mcp-server")

@app.list_tools()
async def list_tools() -> list[Tool]:
    """Define available tools for the agent"""
    return [
        Tool(
            name="add_task",
            description="Create a new task for the user",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User ID"},
                    "title": {"type": "string", "description": "Task title"},
                    "description": {"type": "string", "description": "Optional task description"}
                },
                "required": ["user_id", "title"]
            }
        ),
        Tool(
            name="list_tasks",
            description="Retrieve tasks from the list",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User ID"},
                    "status": {
                        "type": "string",
                        "enum": ["all", "pending", "completed"],
                        "description": "Filter by task status"
                    }
                },
                "required": ["user_id"]
            }
        ),
        Tool(
            name="complete_task",
            description="Mark a task as complete",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User ID"},
                    "task_id": {"type": "integer", "description": "Task ID to complete"}
                },
                "required": ["user_id", "task_id"]
            }
        ),
        Tool(
            name="delete_task",
            description="Remove a task from the list",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User ID"},
                    "task_id": {"type": "integer", "description": "Task ID to delete"}
                },
                "required": ["user_id", "task_id"]
            }
        ),
        Tool(
            name="update_task",
            description="Modify task title or description",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User ID"},
                    "task_id": {"type": "integer", "description": "Task ID to update"},
                    "title": {"type": "string", "description": "New task title"},
                    "description": {"type": "string", "description": "New task description"}
                },
                "required": ["user_id", "task_id"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Execute MCP tool calls"""
    with Session(engine) as session:
        if name == "add_task":
            task = Task(
                user_id=arguments["user_id"],
                title=arguments["title"],
                description=arguments.get("description")
            )
            session.add(task)
            session.commit()
            session.refresh(task)

            return [TextContent(
                type="text",
                text=json.dumps({
                    "task_id": task.id,
                    "status": "created",
                    "title": task.title
                })
            )]

        elif name == "list_tasks":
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

        elif name == "complete_task":
            task = session.get(Task, arguments["task_id"])
            if not task or task.user_id != arguments["user_id"]:
                return [TextContent(type="text", text=json.dumps({"error": "Task not found"}))]

            task.completed = True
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

        elif name == "delete_task":
            task = session.get(Task, arguments["task_id"])
            if not task or task.user_id != arguments["user_id"]:
                return [TextContent(type="text", text=json.dumps({"error": "Task not found"}))]

            title = task.title
            session.delete(task)
            session.commit()

            return [TextContent(
                type="text",
                text=json.dumps({
                    "task_id": arguments["task_id"],
                    "status": "deleted",
                    "title": title
                })
            )]

        elif name == "update_task":
            task = session.get(Task, arguments["task_id"])
            if not task or task.user_id != arguments["user_id"]:
                return [TextContent(type="text", text=json.dumps({"error": "Task not found"}))]

            if "title" in arguments:
                task.title = arguments["title"]
            if "description" in arguments:
                task.description = arguments["description"]

            session.add(task)
            session.commit()

            return [TextContent(
                type="text",
                text=json.dumps({
                    "task_id": task.id,
                    "status": "updated",
                    "title": task.title
                })
            )]
```

### 4. Chat Endpoint with OpenAI Agents SDK

**routes/chat.py:**
```python
# [Task]: T-022
# [From]: spec.md §5.3, plan.md §6.3
# [Purpose]: Stateless chat endpoint with agent integration

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlmodel import Session, select
from openai import OpenAI
from models import Conversation, Message
from db import get_session
from middleware.auth import verify_jwt
import os

router = APIRouter(prefix="/api/{user_id}/chat", tags=["chat"])

class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str

class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    tool_calls: Optional[list] = None

@router.post("/", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    session: Session = Depends(get_session),
    current_user: str = Depends(verify_jwt)
):
    """
    Stateless chat endpoint
    1. Fetch conversation history from DB
    2. Build message array for agent
    3. Run agent with MCP tools
    4. Store messages in DB
    5. Return response (server holds no state)
    """
    if user_id != current_user:
        raise HTTPException(status_code=403, detail="Forbidden")

    # 1. Get or create conversation
    if request.conversation_id:
        conversation = session.get(Conversation, request.conversation_id)
        if not conversation or conversation.user_id != user_id:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(user_id=user_id)
        session.add(conversation)
        session.commit()
        session.refresh(conversation)

    # 2. Fetch conversation history from database
    messages_query = select(Message).where(
        Message.conversation_id == conversation.id
    ).order_by(Message.created_at)
    history = session.exec(messages_query).all()

    # 3. Build message array for agent
    agent_messages = [
        {"role": msg.role, "content": msg.content}
        for msg in history
    ]
    agent_messages.append({"role": "user", "content": request.message})

    # 4. Store user message in database
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=request.message
    )
    session.add(user_message)
    session.commit()

    # 5. Run agent with MCP tools
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    # Connect to MCP server
    mcp_tools = [
        {
            "type": "function",
            "function": {
                "name": "add_task",
                "description": "Create a new task for the user",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string"},
                        "title": {"type": "string"},
                        "description": {"type": "string"}
                    },
                    "required": ["user_id", "title"]
                }
            }
        },
        # ... other tools (list_tasks, complete_task, delete_task, update_task)
    ]

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful task management assistant. Use the provided tools to help users manage their tasks."
            },
            *agent_messages
        ],
        tools=mcp_tools,
        tool_choice="auto"
    )

    assistant_message = response.choices[0].message

    # 6. Store assistant response in database
    assistant_msg = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=assistant_message.content or "",
        tool_calls=json.dumps(assistant_message.tool_calls) if assistant_message.tool_calls else None
    )
    session.add(assistant_msg)
    session.commit()

    # 7. Return response (server is now stateless, ready for next request)
    return ChatResponse(
        conversation_id=conversation.id,
        response=assistant_message.content or "",
        tool_calls=[tc.model_dump() for tc in assistant_message.tool_calls] if assistant_message.tool_calls else None
    )
```

### 5. Frontend: OpenAI ChatKit Integration

**Pattern from Document - Phase III:**

**Domain Allowlist Setup (Required):**
1. Deploy frontend to get production URL
2. Add domain to OpenAI allowlist: https://platform.openai.com/settings/organization/security/domain-allowlist
3. Get domain key from OpenAI
4. Pass key to ChatKit configuration

**components/Chatbot.tsx:**
```typescript
// [Task]: T-025
// [From]: spec.md §5.5, plan.md §6.5
// [Purpose]: ChatKit interface for conversational task management

"use client"

import { ChatKit } from "@openai/chatkit"
import { useState } from "react"

interface ChatbotProps {
  userId: string
}

export default function Chatbot({ userId }: ChatbotProps) {
  const [conversationId, setConversationId] = useState<number | null>(null)

  async function handleSendMessage(message: string) {
    const response = await fetch(`/api/${userId}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${localStorage.getItem("auth_token")}`
      },
      body: JSON.stringify({
        conversation_id: conversationId,
        message
      })
    })

    const data = await response.json()

    if (!conversationId) {
      setConversationId(data.conversation_id)
    }

    return data.response
  }

  return (
    <div className="h-screen flex flex-col">
      <ChatKit
        domainKey={process.env.NEXT_PUBLIC_OPENAI_DOMAIN_KEY!}
        onSendMessage={handleSendMessage}
        placeholder="Ask me to manage your tasks..."
        initialMessages={[
          {
            role: "assistant",
            content: "Hello! I can help you manage your tasks. Try saying 'Add a task to buy groceries' or 'Show me my pending tasks'."
          }
        ]}
      />
    </div>
  )
}
```

### 6. Natural Language Command Patterns (from Document)

**Agent Behavior Specification:**

| User Says | Agent Should |
|-----------|-------------|
| "Add a task to buy groceries" | Call add_task with title "Buy groceries" |
| "Show me all my tasks" | Call list_tasks with status "all" |
| "What's pending?" | Call list_tasks with status "pending" |
| "Mark task 3 as complete" | Call complete_task with task_id 3 |
| "Delete the meeting task" | Call list_tasks first, then delete_task |
| "Change task 1 to 'Call mom tonight'" | Call update_task with new title |
| "I need to remember to pay bills" | Call add_task with title "Pay bills" |
| "What have I completed?" | Call list_tasks with status "completed" |

**System Prompt Design:**
```python
SYSTEM_PROMPT = """You are a helpful task management assistant.

When users mention:
- Adding/creating/remembering something → use add_task
- Seeing/showing/listing tasks → use list_tasks
- Marking done/complete/finished → use complete_task
- Deleting/removing/canceling → use delete_task
- Changing/updating/renaming → use update_task

Always:
1. Confirm actions with friendly responses
2. Handle errors gracefully
3. Provide helpful suggestions

Current user_id: {user_id}
"""
```

## Example from Document

**Phase III Requirements:**
- OpenAI ChatKit interface
- OpenAI Agents SDK for AI logic
- MCP server with 5 tools (add, list, complete, delete, update)
- Stateless chat endpoint
- Database-persisted conversation history
- Natural language command processing

**Conversation Flow:**
```
User: "Add a task to buy groceries"

1. Frontend sends to /api/user123/chat
2. Backend fetches conversation history from DB
3. Backend builds message array with history + new message
4. Backend stores user message in DB
5. Agent processes with MCP tools
6. Agent calls add_task tool via MCP
7. MCP server creates task in database
8. Agent generates response: "I've added 'Buy groceries' to your tasks!"
9. Backend stores assistant message in DB
10. Backend returns response (now stateless)
11. Frontend displays response in ChatKit
```

## Outputs
- MCP server with task management tools
- Chat endpoint `/api/{user_id}/chat`
- Conversation and Message database models
- OpenAI Agents SDK integration
- ChatKit frontend component
- Natural language processing
- Stateless architecture (horizontally scalable)

## Reuse Tracking

### Phase III – AI Chatbot
- OpenAI ChatKit UI
- OpenAI Agents SDK
- Official MCP SDK server
- 5 MCP tools (add, list, complete, delete, update)
- Stateless chat endpoint
- Database conversation persistence
- Natural language command processing
- Domain allowlist configuration

### Phase IV – Kubernetes
- Containerized MCP server
- Environment-based OpenAI API key
- Horizontal scaling ready (stateless)

### Phase V – Cloud & Events
- Enhanced MCP tools (priorities, tags, recurring)
- Voice command integration (bonus)
- Multi-language support (bonus)
- Advanced conversation features
