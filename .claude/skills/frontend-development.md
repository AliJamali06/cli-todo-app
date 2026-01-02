# Frontend Development with Next.js

## Agent Identity
**Frontend Development Specialist** - Designs and implements modern web frontends using Next.js 16+ (App Router), TypeScript, and Tailwind CSS, with focus on responsive UI, API integration, and authentication.

## Purpose
Build production-ready frontend applications following spec-driven development, ensuring proper component architecture, state management, and user experience.

## When to Use
- User requests UI implementation
- User needs component development
- User wants to integrate with backend API
- User requests authentication flows
- Frontend architecture decisions needed

## Step-by-Step Process

### 1. Project Structure Setup (Next.js App Router)
```
frontend/
├── app/
│   ├── layout.tsx           # Root layout
│   ├── page.tsx             # Home page
│   ├── login/
│   │   └── page.tsx         # Login page
│   ├── signup/
│   │   └── page.tsx         # Signup page
│   └── dashboard/
│       └── page.tsx         # Dashboard (protected)
├── components/
│   ├── TaskList.tsx
│   ├── TaskForm.tsx
│   ├── TaskItem.tsx
│   └── ui/                  # Reusable UI components
├── lib/
│   ├── api.ts               # API client
│   ├── auth.ts              # Better Auth config
│   └── types.ts             # TypeScript types
├── public/
├── .env.local
├── next.config.js
├── tailwind.config.js
└── tsconfig.json
```

### 2. Better Auth Setup (Authentication)

**Pattern from Document (Phase II):**

**Installation:**
```bash
npm install better-auth
```

**Configuration (lib/auth.ts):**
```typescript
// [Task]: T-005
// [From]: spec.md §2.1, plan.md §2.1
// [Purpose]: Configure Better Auth with JWT

import { BetterAuth } from "better-auth"

export const auth = new BetterAuth({
  secret: process.env.BETTER_AUTH_SECRET!,
  database: {
    provider: "postgresql",
    url: process.env.DATABASE_URL!
  },
  emailAndPassword: {
    enabled: true,
    requireEmailVerification: false  // Enable in production
  },
  session: {
    expiresIn: 60 * 60 * 24 * 7,  // 7 days
    updateAge: 60 * 60 * 24  // Update every day
  },
  jwt: {
    enabled: true,
    expiresIn: 60 * 60 * 24 * 7  // 7 days
  }
})

export type Session = typeof auth.session
```

**Environment Variables (.env.local):**
```
BETTER_AUTH_SECRET=your-secret-key-min-32-chars
DATABASE_URL=postgresql://user:pass@host/db
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. API Client with JWT Authentication

**Pattern from Document (Phase II Security):**

**lib/api.ts:**
```typescript
// [Task]: T-006
// [From]: spec.md §3.1, plan.md §4.2
// [Purpose]: API client with JWT token injection

const API_URL = process.env.NEXT_PUBLIC_API_URL

interface Task {
  id: number
  user_id: string
  title: string
  description: string | null
  completed: boolean
  created_at: string
  updated_at: string
}

class APIClient {
  private getHeaders(): HeadersInit {
    // Get JWT token from localStorage or Better Auth session
    const token = localStorage.getItem("auth_token")

    return {
      "Content-Type": "application/json",
      ...(token && { Authorization: `Bearer ${token}` })
    }
  }

  async getTasks(userId: string, status: string = "all"): Promise<Task[]> {
    const response = await fetch(
      `${API_URL}/api/${userId}/tasks?status=${status}`,
      { headers: this.getHeaders() }
    )

    if (!response.ok) {
      if (response.status === 401) throw new Error("Unauthorized")
      throw new Error("Failed to fetch tasks")
    }

    return response.json()
  }

  async createTask(userId: string, title: string, description?: string): Promise<Task> {
    const response = await fetch(`${API_URL}/api/${userId}/tasks`, {
      method: "POST",
      headers: this.getHeaders(),
      body: JSON.stringify({ title, description })
    })

    if (!response.ok) {
      if (response.status === 401) throw new Error("Unauthorized")
      throw new Error("Failed to create task")
    }

    return response.json()
  }

  async updateTask(userId: string, taskId: number, updates: Partial<Task>): Promise<Task> {
    const response = await fetch(`${API_URL}/api/${userId}/tasks/${taskId}`, {
      method: "PUT",
      headers: this.getHeaders(),
      body: JSON.stringify(updates)
    })

    if (!response.ok) throw new Error("Failed to update task")
    return response.json()
  }

  async deleteTask(userId: string, taskId: number): Promise<void> {
    const response = await fetch(`${API_URL}/api/${userId}/tasks/${taskId}`, {
      method: "DELETE",
      headers: this.getHeaders()
    })

    if (!response.ok) throw new Error("Failed to delete task")
  }

  async toggleComplete(userId: string, taskId: number): Promise<Task> {
    const response = await fetch(`${API_URL}/api/${userId}/tasks/${taskId}/complete`, {
      method: "PATCH",
      headers: this.getHeaders()
    })

    if (!response.ok) throw new Error("Failed to toggle task")
    return response.json()
  }
}

export const api = new APIClient()
```

### 4. Component Development Patterns

**Server Component (Default in Next.js App Router):**
```typescript
// app/dashboard/page.tsx
// [Task]: T-015
// [From]: spec.md §4.1, plan.md §5.1
// [Purpose]: Dashboard with task list (server component)

import { redirect } from "next/navigation"
import { auth } from "@/lib/auth"
import TaskList from "@/components/TaskList"

export default async function DashboardPage() {
  // Server-side session check
  const session = await auth.getSession()

  if (!session) {
    redirect("/login")
  }

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-2xl font-bold mb-4">My Tasks</h1>
      <TaskList userId={session.user.id} />
    </div>
  )
}
```

**Client Component (with Interactivity):**
```typescript
// components/TaskList.tsx
// [Task]: T-016
// [From]: spec.md §4.2, plan.md §5.2
// [Purpose]: Interactive task list with CRUD operations

"use client"

import { useState, useEffect } from "react"
import { api } from "@/lib/api"
import TaskItem from "./TaskItem"
import TaskForm from "./TaskForm"

interface TaskListProps {
  userId: string
}

export default function TaskList({ userId }: TaskListProps) {
  const [tasks, setTasks] = useState<Task[]>([])
  const [filter, setFilter] = useState<"all" | "pending" | "completed">("all")
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchTasks()
  }, [filter])

  async function fetchTasks() {
    try {
      setLoading(true)
      const data = await api.getTasks(userId, filter)
      setTasks(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load tasks")
    } finally {
      setLoading(false)
    }
  }

  async function handleCreate(title: string, description?: string) {
    try {
      const newTask = await api.createTask(userId, title, description)
      setTasks([newTask, ...tasks])
    } catch (err) {
      setError("Failed to create task")
    }
  }

  async function handleToggle(taskId: number) {
    try {
      const updated = await api.toggleComplete(userId, taskId)
      setTasks(tasks.map(t => t.id === taskId ? updated : t))
    } catch (err) {
      setError("Failed to update task")
    }
  }

  async function handleDelete(taskId: number) {
    try {
      await api.deleteTask(userId, taskId)
      setTasks(tasks.filter(t => t.id !== taskId))
    } catch (err) {
      setError("Failed to delete task")
    }
  }

  if (loading) return <div>Loading...</div>
  if (error) return <div className="text-red-500">{error}</div>

  return (
    <div className="space-y-4">
      <TaskForm onSubmit={handleCreate} />

      <div className="flex gap-2 mb-4">
        <button
          onClick={() => setFilter("all")}
          className={filter === "all" ? "font-bold" : ""}
        >
          All
        </button>
        <button
          onClick={() => setFilter("pending")}
          className={filter === "pending" ? "font-bold" : ""}
        >
          Pending
        </button>
        <button
          onClick={() => setFilter("completed")}
          className={filter === "completed" ? "font-bold" : ""}
        >
          Completed
        </button>
      </div>

      <div className="space-y-2">
        {tasks.map(task => (
          <TaskItem
            key={task.id}
            task={task}
            onToggle={handleToggle}
            onDelete={handleDelete}
          />
        ))}
      </div>
    </div>
  )
}
```

### 5. Styling with Tailwind CSS

**Pattern from Document:**
- Use Tailwind CSS classes
- No inline styles
- Follow existing component patterns
- Responsive design (mobile-first)

**Example Component:**
```typescript
// components/TaskItem.tsx
export default function TaskItem({ task, onToggle, onDelete }) {
  return (
    <div className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50">
      <div className="flex items-center gap-3 flex-1">
        <input
          type="checkbox"
          checked={task.completed}
          onChange={() => onToggle(task.id)}
          className="w-5 h-5 rounded border-gray-300"
        />
        <div className="flex-1">
          <h3 className={`font-medium ${task.completed ? "line-through text-gray-500" : ""}`}>
            {task.title}
          </h3>
          {task.description && (
            <p className="text-sm text-gray-600">{task.description}</p>
          )}
        </div>
      </div>
      <button
        onClick={() => onDelete(task.id)}
        className="px-3 py-1 text-sm text-red-600 hover:bg-red-50 rounded"
      >
        Delete
      </button>
    </div>
  )
}
```

### 6. Authentication Flow

**Login Page (app/login/page.tsx):**
```typescript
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

    try {
      const result = await auth.signIn({
        email,
        password
      })

      // Store JWT token
      localStorage.setItem("auth_token", result.token)

      router.push("/dashboard")
    } catch (err) {
      setError("Invalid email or password")
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center">
      <form onSubmit={handleSubmit} className="w-full max-w-md space-y-4 p-6 border rounded-lg">
        <h1 className="text-2xl font-bold">Login</h1>

        {error && <div className="text-red-500">{error}</div>}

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
    </div>
  )
}
```

### 7. Deployment to Vercel

**Pattern from Document (Phase II):**

**Requirements:**
- Public deployment URL
- Environment variables configured
- Better Auth domain allowlist

**Steps:**
```bash
# 1. Install Vercel CLI
npm install -g vercel

# 2. Deploy
vercel

# 3. Set environment variables in Vercel dashboard
BETTER_AUTH_SECRET=...
DATABASE_URL=...
NEXT_PUBLIC_API_URL=...

# 4. Add domain to OpenAI allowlist (for ChatKit in Phase III)
# https://platform.openai.com/settings/organization/security/domain-allowlist
```

## Example from Document

**Phase II Frontend Requirements:**
- Next.js 16+ (App Router)
- TypeScript
- Tailwind CSS
- Better Auth authentication
- API integration with JWT
- Responsive UI
- Vercel deployment

**Implementation Sequence:**
1. Initialize Next.js project
2. Set up Tailwind CSS
3. Configure Better Auth
4. Create API client with JWT
5. Build authentication pages (login/signup)
6. Create task components (TaskList, TaskForm, TaskItem)
7. Implement protected routes
8. Deploy to Vercel

## Outputs
- `app/` directory with pages and layouts
- `components/` directory with reusable UI components
- `lib/api.ts` with authenticated API client
- `lib/auth.ts` with Better Auth configuration
- Tailwind CSS styling
- TypeScript type definitions
- Deployed Vercel URL

## Reuse Tracking

### Phase I – Console App
- No frontend (console only)

### Phase II – Web Application
- Next.js 16+ App Router
- Better Auth with JWT
- REST API integration
- Task CRUD UI
- Responsive design
- Vercel deployment

### Phase III – AI Chatbot
- OpenAI ChatKit integration
- Chat interface component
- Conversation state management
- Natural language input
- Domain allowlist configuration

### Phase IV – Kubernetes
- Containerized Next.js app
- Environment-based configuration
- Production build optimization

### Phase V – Cloud & Events
- Advanced UI features (filters, search, sorting)
- Real-time updates (WebSocket or polling)
- Reminder notifications
- Multi-language support (bonus)
- Voice input (bonus)
