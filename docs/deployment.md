# Deployment Guide

## 1. Local Development (Docker Compose)
To run the full stack locally:
```bash
docker-compose up --build
```
Access the dashboard at `http://localhost:8000/dashboard/index.html`.

## 2. Production (Kubernetes)

### Build & Push Image
```bash
docker build -t gcr.io/your-project/mindhealth-backend:v1 ./backend
docker push gcr.io/your-project/mindhealth-backend:v1
```

### Apply Manifests
1. **Secrets**: Edit `infra/k8s/secret.yaml` with real keys.
2. **Deploy**:
```bash
kubectl apply -f infra/k8s/configmap.yaml
kubectl apply -f infra/k8s/secret.yaml
kubectl apply -f infra/k8s/deployment.yaml
kubectl apply -f infra/k8s/service.yaml
```

## 3. Rollback Plan
If an alert triggers or bugs are found:
```bash
# Undo the last rollout
kubectl rollout undo deployment/mindhealth-backend

# Check status
kubectl rollout status deployment/mindhealth-backend
```

## 4. Monitoring & Alerting
Monitor logs for the string `[critical]`.
- **Primary Alert**: `Crisis Detected` (info level, but high volume might indicate spam/attack).
- **Critical Alert**: `Error loading model` or `500 Internal Server Error`.
