# Cloud-Native Architecture with Kafka & Dapr

## Agent Identity
**Cloud-Native Architecture Specialist** - Designs and implements event-driven, distributed systems using Kafka for messaging and Dapr for distributed application runtime, following cloud-native patterns.

## Purpose
Build scalable, event-driven microservices architectures with decoupled components, asynchronous communication, and cloud-portable abstractions.

## When to Use
- User requests event-driven architecture
- User needs asynchronous messaging
- User wants microservices communication
- User requests Kafka integration
- User needs Dapr implementation
- Distributed system patterns needed

## Step-by-Step Process

### 1. Architecture Overview (from Document - Phase V)

**Event-Driven Todo System:**
```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Todo Service   │────▶│  Kafka Topic    │────▶│  Notification   │
│  (Main API)     │     │  task-events    │     │  Service        │
│                 │     └─────────────────┘     │  (Consumer)     │
│  - CRUD ops     │                             │  - Send emails  │
│  - Publish      │     ┌─────────────────┐     │  - Push notify  │
│    events       │────▶│  Kafka Topic    │     └─────────────────┘
└─────────────────┘     │  reminders      │
                        └─────────────────┘
                                │
                        ┌───────▼─────────┐     ┌─────────────────┐
                        │  Recurring Task │────▶│  Kafka Topic    │
                        │  Service        │     │  task-updates   │
                        │  (Consumer)     │     └─────────────────┘
                        │  - Spawn tasks  │              │
                        └─────────────────┘     ┌────────▼────────┐
                                                │  WebSocket      │
                                                │  Service        │
                                                │  (Real-time)    │
                                                └─────────────────┘
```

**Why Kafka for Todo App (from Document):**
- **Decoupled services:** Notification logic separate from main app
- **Async processing:** Recurring tasks don't block API
- **Audit trail:** Complete event history
- **Real-time sync:** Multi-client updates
- **Scalable:** Independent service scaling

### 2. Kafka Topic Design

**Topics from Document:**

| Topic | Purpose | Producers | Consumers |
|-------|---------|-----------|-----------|
| `task-events` | All task CRUD operations | Chat API, Todo API | Notification Service, Audit Service |
| `reminders` | Scheduled reminder triggers | Reminder Scheduler | Notification Service |
| `task-updates` | Real-time client sync | Chat API, Todo API | WebSocket Service |

**Event Schemas:**

**Task Event:**
```python
from pydantic import BaseModel
from datetime import datetime
from typing import Literal, Optional

class TaskEvent(BaseModel):
    """Event published when tasks are modified"""
    event_type: Literal["created", "updated", "completed", "deleted"]
    task_id: int
    task_data: dict  # Full task object
    user_id: str
    timestamp: datetime
    metadata: Optional[dict] = None

# Example
{
    "event_type": "created",
    "task_id": 123,
    "task_data": {
        "id": 123,
        "title": "Buy groceries",
        "description": "Milk, eggs, bread",
        "completed": false,
        "due_date": "2026-01-05T10:00:00Z"
    },
    "user_id": "user_abc",
    "timestamp": "2026-01-02T14:30:00Z",
    "metadata": {
        "source": "chatbot",
        "conversation_id": 456
    }
}
```

**Reminder Event:**
```python
class ReminderEvent(BaseModel):
    """Event published when reminder triggers"""
    task_id: int
    title: str
    due_at: datetime
    remind_at: datetime
    user_id: str
    notification_channel: Literal["email", "push", "sms"]

# Example
{
    "task_id": 123,
    "title": "Buy groceries",
    "due_at": "2026-01-05T10:00:00Z",
    "remind_at": "2026-01-05T09:00:00Z",
    "user_id": "user_abc",
    "notification_channel": "push"
}
```

### 3. Kafka Producer Implementation

**Publishing Events from Todo API:**
```python
# [Task]: T-045
# [From]: spec.md §9.1, plan.md §10.1
# [Purpose]: Publish task events to Kafka

from aiokafka import AIOKafkaProducer
import json
import os

class EventPublisher:
    """Kafka event publisher for task events"""

    def __init__(self):
        self.bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS")
        self.producer = None

    async def start(self):
        """Initialize Kafka producer"""
        self.producer = AIOKafkaProducer(
            bootstrap_servers=self.bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        await self.producer.start()

    async def stop(self):
        """Cleanup producer"""
        if self.producer:
            await self.producer.stop()

    async def publish_task_event(
        self,
        event_type: str,
        task_id: int,
        task_data: dict,
        user_id: str
    ):
        """Publish task event to task-events topic"""
        event = {
            "event_type": event_type,
            "task_id": task_id,
            "task_data": task_data,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat()
        }

        await self.producer.send("task-events", value=event)

    async def publish_reminder(self, reminder_data: dict):
        """Publish reminder event to reminders topic"""
        await self.producer.send("reminders", value=reminder_data)

    async def publish_task_update(self, update_data: dict):
        """Publish real-time update to task-updates topic"""
        await self.producer.send("task-updates", value=update_data)

# Usage in API routes
event_publisher = EventPublisher()

@app.on_event("startup")
async def startup():
    await event_publisher.start()

@app.on_event("shutdown")
async def shutdown():
    await event_publisher.stop()

@app.post("/api/{user_id}/tasks")
async def create_task(user_id: str, task: TaskCreate):
    # Create task in database
    db_task = Task(user_id=user_id, title=task.title, description=task.description)
    session.add(db_task)
    session.commit()

    # Publish event
    await event_publisher.publish_task_event(
        event_type="created",
        task_id=db_task.id,
        task_data=db_task.dict(),
        user_id=user_id
    )

    return db_task
```

### 4. Kafka Consumer Implementation

**Notification Service (Consumer):**
```python
# [Task]: T-046
# [From]: spec.md §9.2, plan.md §10.2
# [Purpose]: Consume task events and send notifications

from aiokafka import AIOKafkaConsumer
import json
import asyncio

class NotificationService:
    """Consumes task events and sends notifications"""

    def __init__(self):
        self.bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS")
        self.consumer = None

    async def start(self):
        """Initialize and run consumer"""
        self.consumer = AIOKafkaConsumer(
            "task-events",
            "reminders",
            bootstrap_servers=self.bootstrap_servers,
            group_id="notification-service",
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
        await self.consumer.start()

        try:
            async for message in self.consumer:
                await self.process_event(message.topic, message.value)
        finally:
            await self.consumer.stop()

    async def process_event(self, topic: str, event: dict):
        """Process events from different topics"""
        if topic == "task-events":
            await self.handle_task_event(event)
        elif topic == "reminders":
            await self.handle_reminder(event)

    async def handle_task_event(self, event: dict):
        """Send notification when task is created/completed"""
        if event["event_type"] == "created":
            await self.send_notification(
                user_id=event["user_id"],
                message=f"New task created: {event['task_data']['title']}"
            )
        elif event["event_type"] == "completed":
            await self.send_notification(
                user_id=event["user_id"],
                message=f"Task completed: {event['task_data']['title']}"
            )

    async def handle_reminder(self, event: dict):
        """Send reminder notification"""
        await self.send_notification(
            user_id=event["user_id"],
            message=f"Reminder: {event['title']} is due soon!",
            channel=event["notification_channel"]
        )

    async def send_notification(self, user_id: str, message: str, channel: str = "push"):
        """Send notification via appropriate channel"""
        # Implementation: email, push, SMS
        print(f"[NOTIFICATION] {channel.upper()} to {user_id}: {message}")

# Run consumer
if __name__ == "__main__":
    service = NotificationService()
    asyncio.run(service.start())
```

### 5. Dapr Integration (from Document)

**Why Dapr:**
- Abstracts Kafka behind HTTP API
- Swap Kafka for RabbitMQ with config change
- Built-in retries, circuit breakers
- Service discovery
- Secrets management

**Dapr Pub/Sub Component (kafka-pubsub.yaml):**
```yaml
# [Task]: T-050
# [From]: spec.md §9.5, plan.md §10.5
# [Purpose]: Dapr Kafka pub/sub component

apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
  namespace: default
spec:
  type: pubsub.kafka
  version: v1
  metadata:
    - name: brokers
      value: "kafka:9092"
    - name: consumerGroup
      value: "todo-service"
    - name: authType
      value: "none"  # Use SASL for production
```

**Publishing with Dapr (replaces kafka-python):**
```python
# [Task]: T-051
# [From]: spec.md §9.6, plan.md §10.6
# [Purpose]: Publish events via Dapr sidecar

import httpx

async def publish_task_event_dapr(event_type: str, task_id: int, task_data: dict, user_id: str):
    """Publish via Dapr instead of Kafka client"""
    event = {
        "event_type": event_type,
        "task_id": task_id,
        "task_data": task_data,
        "user_id": user_id,
        "timestamp": datetime.utcnow().isoformat()
    }

    # Dapr sidecar at localhost:3500
    await httpx.post(
        "http://localhost:3500/v1.0/publish/kafka-pubsub/task-events",
        json=event
    )
```

**Subscribing with Dapr:**
```python
# [Task]: T-052
# [From]: spec.md §9.7, plan.md §10.7
# [Purpose]: Subscribe to events via Dapr

from fastapi import FastAPI, Request

app = FastAPI()

# Dapr subscription endpoint
@app.get("/dapr/subscribe")
async def subscribe():
    """Tell Dapr which topics to subscribe to"""
    return [
        {
            "pubsubname": "kafka-pubsub",
            "topic": "task-events",
            "route": "/events/task-events"
        },
        {
            "pubsubname": "kafka-pubsub",
            "topic": "reminders",
            "route": "/events/reminders"
        }
    ]

# Event handlers
@app.post("/events/task-events")
async def handle_task_event(request: Request):
    """Dapr calls this when task-events message arrives"""
    event = await request.json()

    # Process event
    print(f"Received task event: {event['data']}")

    return {"status": "SUCCESS"}

@app.post("/events/reminders")
async def handle_reminder(request: Request):
    """Dapr calls this when reminders message arrives"""
    event = await request.json()

    # Send notification
    print(f"Reminder: {event['data']}")

    return {"status": "SUCCESS"}
```

### 6. Dapr State Management

**Pattern from Document - Conversation State:**

**State Store Component (statestore.yaml):**
```yaml
# [Task]: T-053
# [From]: spec.md §9.8, plan.md §10.8
# [Purpose]: Dapr PostgreSQL state store

apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
  namespace: default
spec:
  type: state.postgresql
  version: v1
  metadata:
    - name: connectionString
      value: "host=neon.db user=... password=... dbname=todo"
```

**Using State API:**
```python
# [Task]: T-054
# [From]: spec.md §9.9, plan.md §10.9
# [Purpose]: Store conversation state via Dapr

import httpx

async def save_conversation_state(conversation_id: int, messages: list):
    """Save state via Dapr instead of direct DB"""
    await httpx.post(
        "http://localhost:3500/v1.0/state/statestore",
        json=[{
            "key": f"conversation-{conversation_id}",
            "value": {"messages": messages}
        }]
    )

async def get_conversation_state(conversation_id: int):
    """Retrieve state via Dapr"""
    response = await httpx.get(
        f"http://localhost:3500/v1.0/state/statestore/conversation-{conversation_id}"
    )
    return response.json()
```

### 7. Dapr Jobs API for Scheduled Reminders

**Pattern from Document:**

**Schedule Reminder at Exact Time:**
```python
# [Task]: T-055
# [From]: spec.md §9.10, plan.md §10.10
# [Purpose]: Schedule reminders with Dapr Jobs API

import httpx
from datetime import datetime

async def schedule_reminder(task_id: int, remind_at: datetime, user_id: str):
    """Schedule reminder using Dapr Jobs API (not cron polling)"""
    await httpx.post(
        f"http://localhost:3500/v1.0-alpha1/jobs/reminder-task-{task_id}",
        json={
            "dueTime": remind_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": {
                "task_id": task_id,
                "user_id": user_id,
                "type": "reminder"
            }
        }
    )

# Job trigger callback
@app.post("/api/jobs/trigger")
async def handle_job_trigger(request: Request):
    """Dapr calls this at scheduled time"""
    job_data = await request.json()

    if job_data["data"]["type"] == "reminder":
        # Publish reminder event via Dapr PubSub
        await httpx.post(
            "http://localhost:3500/v1.0/publish/kafka-pubsub/reminders",
            json=job_data["data"]
        )

    return {"status": "SUCCESS"}
```

**Benefits over Cron:**
- Exact timing (not "within 5 minutes")
- No polling overhead
- Scales better (no DB scans every minute)
- Same pattern for recurring task spawns

### 8. Kafka Service Recommendations (from Document)

**For Cloud Deployment:**

| Service | Free Tier | Best For |
|---------|-----------|----------|
| **Redpanda Cloud** ⭐ | Free Serverless | Kafka-compatible, no Zookeeper, fast |
| Confluent Cloud | $400 credit (30d) | Industry standard, Schema Registry |
| CloudKarafka | Developer Duck | Simple, 5 topics free |
| Self-hosted (Strimzi) | Free (compute only) | Full control, learning |

**For Local (Minikube):**
- **Redpanda Docker** ⭐ - Single binary, no Zookeeper
- Bitnami Kafka Helm - Kubernetes-native
- Strimzi Operator - Production-grade K8s operator

**Redpanda Cloud Quick Setup:**
```bash
# 1. Sign up at redpanda.com/cloud
# 2. Create Serverless cluster (free tier)
# 3. Create topics: task-events, reminders, task-updates
# 4. Copy bootstrap server URL and credentials
# 5. Use in application

# Python client (same as Kafka)
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers="YOUR-CLUSTER.cloud.redpanda.com:9092",
    security_protocol="SASL_SSL",
    sasl_mechanism="SCRAM-SHA-256",
    sasl_plain_username="YOUR-USERNAME",
    sasl_plain_password="YOUR-PASSWORD"
)
```

### 9. Self-Hosted Kafka on Kubernetes (Strimzi)

**Pattern from Document:**
```bash
# Install Strimzi operator
kubectl create namespace kafka
kubectl apply -f https://strimzi.io/install/latest?namespace=kafka

# kafka-cluster.yaml
apiVersion: kafka.strimzi.io/v1beta2
kind: Kafka
metadata:
  name: taskflow-kafka
  namespace: kafka
spec:
  kafka:
    replicas: 1
    listeners:
      - name: plain
        port: 9092
        type: internal
    storage:
      type: ephemeral
  zookeeper:
    replicas: 1
    storage:
      type: ephemeral

# Deploy
kubectl apply -f kafka-cluster.yaml

# Verify
kubectl get kafka -n kafka
```

## Example from Document

**Phase V Requirements:**
- Kafka for event streaming
- Dapr for distributed runtime
- Event-driven architecture (task-events, reminders, task-updates)
- Notification service (consumer)
- Recurring task service (consumer)
- Scheduled reminders with Dapr Jobs API
- Real-time WebSocket updates

**Architecture Benefits:**
- **Without Kafka/Dapr:** Tight coupling, synchronous processing, no history
- **With Kafka/Dapr:** Loose coupling, async processing, audit trail, real-time sync

## Outputs
- Kafka topic design and schemas
- Event publishers (producers)
- Event consumers (notification, recurring tasks)
- Dapr components (pub/sub, state, jobs, secrets)
- Event-driven architecture diagrams
- Redpanda Cloud or self-hosted Kafka setup
- Dapr sidecar integration

## Reuse Tracking

### Phase V – Cloud & Events
- Kafka topics (task-events, reminders, task-updates)
- Event producers in API
- Notification service (consumer)
- Recurring task service (consumer)
- Dapr Pub/Sub abstraction
- Dapr State Management
- Dapr Jobs API for reminders
- Dapr Secrets Management
- Redpanda Cloud or Strimzi self-hosted
- Real-time WebSocket service
