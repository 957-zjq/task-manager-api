#!/usr/bin/env bash
# Task Manager — Minikube deployment script (Linux/macOS)
set -euo pipefail

echo "=== Task Manager Minikube Deployment ==="

# Step 1: Ensure Minikube is running
if ! minikube status --format "{{.Host}}" 2>/dev/null | grep -q "Running"; then
    echo "[1/5] Starting Minikube..."
    minikube start --driver=docker --kubernetes-version=v1.30.0
else
    echo "[1/5] Minikube is already running"
fi

# Step 2: Use Minikube's Docker daemon
echo "[2/5] Using Minikube Docker daemon..."
eval "$(minikube docker-env)"

# Step 3: Build Docker image inside Minikube
echo "[3/5] Building Docker image..."
docker build -t task-manager:latest .

# Step 4: Deploy to Kubernetes
echo "[4/5] Deploying to Kubernetes..."
kubectl apply -f k8s/deployment.yaml

# Step 5: Wait for pods and show status
echo "[5/5] Waiting for pods to be ready..."
kubectl wait --for=condition=ready pod -l app=task-manager --timeout=60s

echo ""
echo "=== Deployment Complete ==="
echo "Access the API at:"
minikube service task-manager-service --url

echo ""
echo "Available endpoints:"
echo "  GET  /health          - Health check"
echo "  GET  /api/tasks/      - List all tasks"
echo "  POST /api/tasks/      - Create a task"
echo "  GET  /api/tasks/:id   - Get a task"
echo "  PUT  /api/tasks/:id   - Update a task"
echo "  DEL  /api/tasks/:id   - Delete a task"
