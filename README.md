# Monoline – Docker & Kubernetes Project

Monoline is a web application consisting of an Nginx frontend, a Flask backend API, and a MySQL database. The project demonstrates Docker, Docker Compose, Docker Hub, and Kubernetes.

## Project Structure

- `frontend/`: HTML, CSS, JavaScript, and Nginx configuration.
- `backend/`: Flask API and its Dockerfile.
- `database/`: MySQL initialization script.
- `kubernetes/deployment.yaml`: Kubernetes Deployments and Services.
- `docker-compose.yml`: Local multi-container setup.
- `.env.example`: Example environment variables.

## Docker Compose – Run Locally

From the project root, run:

```bash
docker compose up --build
```

Open the application:

http://localhost:8080

To stop the containers:

```bash
docker compose down
```

## Docker Hub Images

The project images are published on Docker Hub:

- Frontend: https://hub.docker.com/r/mohamedelnemsa/monoline-frontend
- Backend: https://hub.docker.com/r/mohamedelnemsa/monoline-backend

Pull the images:

```bash
docker pull mohamedelnemsa/monoline-frontend:latest
docker pull mohamedelnemsa/monoline-backend:latest
```

## Kubernetes Deployment

Make sure Kubernetes is enabled in Docker Desktop.

Check the cluster:

```bash
kubectl config current-context
kubectl get nodes
```

Deploy the application:

```bash
kubectl apply -f kubernetes/deployment.yaml
```

Check Deployments, Pods, and Services:

```bash
kubectl get deployments
kubectl get pods
kubectl get services
```

Wait for the frontend Deployment:

```bash
kubectl rollout status deployment/monoline-frontend
```

Open the application:

http://localhost:30080

## Kubernetes Architecture

The application uses three Kubernetes Deployments:

- `monoline-frontend`: 3 replicas running the Nginx frontend.
- `monoline-backend`: 1 replica running the Flask API.
- `monoline-database`: 1 replica running MySQL.

There are five application Pods in total when all replicas are ready.

The Services are:

- `monoline-frontend`: NodePort service on port 30080.
- `backend`: ClusterIP service on port 5000.
- `database`: ClusterIP service on port 3306.

Nginx forwards API requests to the Kubernetes Service named `backend`.

## Useful Kubernetes Commands

```bash
kubectl get pods -o wide
kubectl describe deployment monoline-frontend
kubectl logs deployment/monoline-frontend
kubectl scale deployment monoline-frontend --replicas=3
kubectl delete -f kubernetes/deployment.yaml
```

## Database Note

The Kubernetes database currently uses `emptyDir` storage for simplicity. Database data is temporary and may be lost if the database Pod is recreated.

Docker Compose uses a named volume for MySQL data persistence.

## Technologies

- Docker
- Docker Compose
- Docker Hub
- Kubernetes
- Nginx
- Python Flask
- MySQL