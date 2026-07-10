# Task Manager — Minikube deployment script (Windows PowerShell)
Write-Host "=== Task Manager Minikube Deployment ===" -ForegroundColor Cyan

# Step 1: Ensure Minikube is running
$minikubeStatus = minikube status --format "{{.Host}}" 2>$null
if ($minikubeStatus -ne "Running") {
    Write-Host "[1/5] Starting Minikube..." -ForegroundColor Yellow
    minikube start --driver=docker --kubernetes-version=v1.30.0
} else {
    Write-Host "[1/5] Minikube is already running" -ForegroundColor Green
}

# Step 2: Use Minikube's Docker daemon
Write-Host "[2/5] Using Minikube Docker daemon..." -ForegroundColor Yellow
minikube docker-env | Invoke-Expression

# Step 3: Build Docker image inside Minikube
Write-Host "[3/5] Building Docker image..." -ForegroundColor Yellow
docker build -t task-manager:latest .

# Step 4: Deploy to Kubernetes
Write-Host "[4/5] Deploying to Kubernetes..." -ForegroundColor Yellow
kubectl apply -f k8s/deployment.yaml

# Step 5: Wait for pods and show status
Write-Host "[5/5] Waiting for pods to be ready..." -ForegroundColor Yellow
kubectl wait --for=condition=ready pod -l app=task-manager --timeout=60s

Write-Host "`n=== Deployment Complete ===" -ForegroundColor Green
Write-Host "Access the API at:" -ForegroundColor Cyan
minikube service task-manager-service --url

Write-Host "`nAvailable endpoints:" -ForegroundColor Cyan
Write-Host "  GET  /health`t`t- Health check"
Write-Host "  GET  /api/tasks/`t`t- List all tasks"
Write-Host "  POST /api/tasks/`t`t- Create a task"
Write-Host "  GET  /api/tasks/:id`t- Get a task"
Write-Host "  PUT  /api/tasks/:id`t- Update a task"
Write-Host "  DEL  /api/tasks/:id`t- Delete a task"
