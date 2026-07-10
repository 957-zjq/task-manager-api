# Kubernetes Deployment Configuration

This directory contains Kubernetes manifests for deploying the Task Manager API.

## Files

- `namespace.yaml` - Defines the `task-manager` namespace
- `configmap.yaml` - Application configuration settings
- `deployment.yaml` - Deployment configuration with 2 replicas
- `service.yaml` - NodePort service exposing port 30080
- `ingress.yaml` - Ingress configuration for external access

## Quick Start

Apply all configurations:

```bash
kubectl apply -f namespace.yaml
kubectl apply -f configmap.yaml
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f ingress.yaml
```

Or apply all at once:

```bash
kubectl apply -f .
```

## Access the Service

After deployment, access the service at:

```
http://<node-ip>:30080
```

Or add `task-manager.local` to your `/etc/hosts`:

```
127.0.0.1 task-manager.local
```

Then access at: `http://task-manager.local`

## Check Status

```bash
# Check pods
kubectl get pods -n task-manager

# Check service
kubectl get svc -n task-manager

# View logs
kubectl logs -n task-manager -l app=task-manager
```

## Delete Deployment

```bash
kubectl delete -f .
```
