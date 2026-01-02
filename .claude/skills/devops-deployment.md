# DevOps & Kubernetes Deployment

## Agent Identity
**DevOps Deployment Specialist** - Implements containerization with Docker, orchestrates deployments with Kubernetes/Minikube, and uses AI-assisted DevOps tools (kubectl-ai, kagent, Gordon) for intelligent operations.

## Purpose
Deploy applications to local and cloud Kubernetes clusters using Helm charts, with Docker containerization and AI-powered DevOps workflows.

## When to Use
- User requests containerization
- User needs Kubernetes deployment
- User wants Helm chart creation
- User requests local cluster setup
- DevOps automation needed

## Step-by-Step Process

### 1. Containerization with Docker (Phase IV)

**Pattern from Document - Use Docker AI Agent (Gordon):**

**Docker AI Capabilities:**
```bash
# Check Gordon capabilities
docker ai "What can you do?"

# Generate Dockerfile
docker ai "Create a production Dockerfile for a Next.js application"

# Build and optimize
docker ai "Build and optimize this Docker image"

# Troubleshoot
docker ai "Why is my container failing to start?"
```

**Frontend Dockerfile (Next.js):**
```dockerfile
# [Task]: T-030
# [From]: spec.md §7.1, plan.md §8.1
# [Purpose]: Production-ready Next.js container

# Stage 1: Dependencies
FROM node:20-alpine AS deps
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

# Stage 2: Builder
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 3: Runner
FROM node:20-alpine AS runner
WORKDIR /app

ENV NODE_ENV=production

RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs

EXPOSE 3000

ENV PORT 3000
ENV HOSTNAME "0.0.0.0"

CMD ["node", "server.js"]
```

**Backend Dockerfile (FastAPI):**
```dockerfile
# [Task]: T-031
# [From]: spec.md §7.2, plan.md §8.2
# [Purpose]: Production-ready FastAPI container

FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1001 appuser && chown -R appuser:appuser /app
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**docker-compose.yml (Local Development):**
```yaml
version: '3.8'

services:
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
      - BETTER_AUTH_SECRET=${BETTER_AUTH_SECRET}
    depends_on:
      - backend

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - BETTER_AUTH_SECRET=${BETTER_AUTH_SECRET}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    depends_on:
      - db

  db:
    image: postgres:16-alpine
    environment:
      - POSTGRES_USER=todouser
      - POSTGRES_PASSWORD=todopass
      - POSTGRES_DB=tododb
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### 2. Minikube Setup (Local Kubernetes)

**Installation:**
```bash
# Install Minikube
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube

# Start cluster
minikube start --cpus=4 --memory=8192

# Enable addons
minikube addons enable ingress
minikube addons enable metrics-server

# Verify
kubectl get nodes
```

### 3. Helm Chart Creation

**Pattern from Document - Use kubectl-ai or kagent:**

**Using kubectl-ai:**
```bash
# Install kubectl-ai
pip install kubectl-ai

# Generate Helm chart
kubectl-ai "create a Helm chart for a todo application with frontend and backend services"

# Generate deployment
kubectl-ai "deploy the todo frontend with 2 replicas"

# Troubleshoot
kubectl-ai "check why the pods are failing"
```

**Using kagent:**
```bash
# Install kagent
# Follow: https://github.com/kagent-ai/kagent

# Analyze cluster
kagent "analyze the cluster health"

# Optimize resources
kagent "optimize resource allocation for the todo app"

# Generate manifests
kagent "create Kubernetes manifests for a full-stack todo application"
```

**Helm Chart Structure:**
```
helm-chart/
├── Chart.yaml
├── values.yaml
├── templates/
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── configmap.yaml
│   ├── secrets.yaml
│   └── ingress.yaml
```

**Chart.yaml:**
```yaml
# [Task]: T-035
# [From]: spec.md §7.5, plan.md §8.5
# [Purpose]: Helm chart metadata

apiVersion: v2
name: todo-app
description: A Helm chart for Todo Application
type: application
version: 1.0.0
appVersion: "1.0.0"
```

**values.yaml:**
```yaml
# [Task]: T-036
# [From]: spec.md §7.6, plan.md §8.6
# [Purpose]: Helm chart configuration values

frontend:
  replicaCount: 2
  image:
    repository: todo-frontend
    tag: "latest"
    pullPolicy: IfNotPresent
  service:
    type: ClusterIP
    port: 3000
  env:
    - name: NEXT_PUBLIC_API_URL
      value: "http://backend:8000"
    - name: BETTER_AUTH_SECRET
      valueFrom:
        secretKeyRef:
          name: todo-secrets
          key: auth-secret

backend:
  replicaCount: 3
  image:
    repository: todo-backend
    tag: "latest"
    pullPolicy: IfNotPresent
  service:
    type: ClusterIP
    port: 8000
  env:
    - name: DATABASE_URL
      valueFrom:
        secretKeyRef:
          name: todo-secrets
          key: database-url
    - name: OPENAI_API_KEY
      valueFrom:
        secretKeyRef:
          name: todo-secrets
          key: openai-api-key

ingress:
  enabled: true
  className: nginx
  hosts:
    - host: todo.local
      paths:
        - path: /
          pathType: Prefix
          service: frontend
        - path: /api
          pathType: Prefix
          service: backend
```

**templates/frontend-deployment.yaml:**
```yaml
# [Task]: T-037
# [From]: spec.md §7.7, plan.md §8.7
# [Purpose]: Frontend deployment manifest

apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-frontend
  labels:
    app: {{ .Release.Name }}-frontend
spec:
  replicas: {{ .Values.frontend.replicaCount }}
  selector:
    matchLabels:
      app: {{ .Release.Name }}-frontend
  template:
    metadata:
      labels:
        app: {{ .Release.Name }}-frontend
    spec:
      containers:
      - name: frontend
        image: "{{ .Values.frontend.image.repository }}:{{ .Values.frontend.image.tag }}"
        imagePullPolicy: {{ .Values.frontend.image.pullPolicy }}
        ports:
        - containerPort: 3000
        env:
        {{- range .Values.frontend.env }}
        - name: {{ .name }}
          {{- if .value }}
          value: {{ .value | quote }}
          {{- else if .valueFrom }}
          valueFrom:
            {{- toYaml .valueFrom | nindent 12 }}
          {{- end }}
        {{- end }}
        livenessProbe:
          httpGet:
            path: /
            port: 3000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /
            port: 3000
          initialDelaySeconds: 5
          periodSeconds: 5
        resources:
          requests:
            memory: "256Mi"
            cpu: "100m"
          limits:
            memory: "512Mi"
            cpu: "500m"
```

**templates/backend-deployment.yaml:**
```yaml
# [Task]: T-038
# [From]: spec.md §7.8, plan.md §8.8
# [Purpose]: Backend deployment manifest

apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-backend
  labels:
    app: {{ .Release.Name }}-backend
spec:
  replicas: {{ .Values.backend.replicaCount }}
  selector:
    matchLabels:
      app: {{ .Release.Name }}-backend
  template:
    metadata:
      labels:
        app: {{ .Release.Name }}-backend
    spec:
      containers:
      - name: backend
        image: "{{ .Values.backend.image.repository }}:{{ .Values.backend.image.tag }}"
        imagePullPolicy: {{ .Values.backend.image.pullPolicy }}
        ports:
        - containerPort: 8000
        env:
        {{- range .Values.backend.env }}
        - name: {{ .name }}
          {{- if .value }}
          value: {{ .value | quote }}
          {{- else if .valueFrom }}
          valueFrom:
            {{- toYaml .valueFrom | nindent 12 }}
          {{- end }}
        {{- end }}
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
```

**templates/secrets.yaml:**
```yaml
# [Task]: T-039
# [From]: spec.md §7.9, plan.md §8.9
# [Purpose]: Kubernetes secrets for sensitive data

apiVersion: v1
kind: Secret
metadata:
  name: todo-secrets
type: Opaque
stringData:
  auth-secret: {{ .Values.secrets.authSecret | quote }}
  database-url: {{ .Values.secrets.databaseUrl | quote }}
  openai-api-key: {{ .Values.secrets.openaiApiKey | quote }}
```

### 4. Deployment Workflow

**Build and Push Images:**
```bash
# Build images
docker build -t todo-frontend:latest ./frontend
docker build -t todo-backend:latest ./backend

# Tag for Minikube (use local images)
eval $(minikube docker-env)
docker build -t todo-frontend:latest ./frontend
docker build -t todo-backend:latest ./backend

# Or push to registry
docker tag todo-frontend:latest yourusername/todo-frontend:latest
docker push yourusername/todo-frontend:latest
```

**Deploy with Helm:**
```bash
# Create secrets
kubectl create secret generic todo-secrets \
  --from-literal=auth-secret='your-secret' \
  --from-literal=database-url='postgresql://...' \
  --from-literal=openai-api-key='sk-...'

# Install Helm chart
helm install todo-app ./helm-chart

# Upgrade
helm upgrade todo-app ./helm-chart

# Verify
kubectl get pods
kubectl get services
kubectl get ingress

# Access application
minikube service todo-app-frontend --url
```

### 5. AI-Assisted Operations

**Using kubectl-ai:**
```bash
# Scale deployment
kubectl-ai "scale the backend to handle more load"

# Troubleshoot
kubectl-ai "check why the pods are failing"
kubectl-ai "show me the logs for failed pods"

# Resource optimization
kubectl-ai "analyze resource usage and suggest optimizations"
```

**Using kagent:**
```bash
# Cluster health analysis
kagent "analyze the cluster health"

# Performance optimization
kagent "optimize resource allocation for the todo app"

# Security audit
kagent "check for security issues in the deployment"
```

### 6. Monitoring and Debugging

**Common kubectl Commands:**
```bash
# Check pod status
kubectl get pods -w

# View logs
kubectl logs -f deployment/todo-app-backend

# Describe resources
kubectl describe pod <pod-name>

# Port forward for debugging
kubectl port-forward deployment/todo-app-backend 8000:8000

# Execute commands in pod
kubectl exec -it <pod-name> -- /bin/sh

# View events
kubectl get events --sort-by='.lastTimestamp'
```

## Example from Document

**Phase IV Requirements:**
- Docker containerization (use Gordon if available)
- Minikube local cluster
- Helm charts for deployment
- kubectl-ai and/or kagent for AI-assisted operations
- Working Kubernetes deployment

**Implementation Sequence:**
1. Create Dockerfiles for frontend and backend
2. Build and test containers locally (docker-compose)
3. Set up Minikube cluster
4. Create Helm chart structure
5. Define deployments, services, ingress
6. Create secrets for sensitive data
7. Deploy to Minikube with Helm
8. Verify all services running
9. Test application access
10. Use kubectl-ai/kagent for optimization

## Outputs
- Dockerfiles for frontend and backend
- docker-compose.yml for local development
- Helm chart with templates
- Kubernetes manifests (deployments, services, ingress, secrets)
- Deployed application on Minikube
- AI-assisted deployment workflows

## Reuse Tracking

### Phase IV – Local Kubernetes
- Docker containerization
- Multi-stage builds
- Minikube cluster setup
- Helm chart creation
- Deployments with health checks
- Services and ingress
- Secrets management
- kubectl-ai/kagent usage
- Resource limits and requests

### Phase V – Cloud Deployment
- Cloud Kubernetes (AKS/GKE/OKE)
- Container registry (Docker Hub, ACR, GCR)
- CI/CD with GitHub Actions
- Production secrets management
- Horizontal Pod Autoscaler
- Monitoring and logging
- Advanced Helm features
