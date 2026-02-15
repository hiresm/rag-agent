# Running Qdrant Locally with Docker

Quick guide for running Qdrant locally in Docker (Windows).
Based on the official Quickstart:
https://qdrant.tech/documentation/quickstart/

## Prerequisites

- Docker Desktop installed and running

## Quick start (script)

Run the helper script to pull the image and start Qdrant:

```powershell
./run_qdrant.ps1
```

Optional parameters:

```powershell
./run_qdrant.ps1 -Image qdrant/qdrant -ContainerName qdrant-local -VolumeName qdrant_storage
```

## 1) Pull the image

```bash
docker pull qdrant/qdrant
```

## 2) Create a persistent volume (recommended on Windows)

```bash
docker volume create qdrant_storage
```

## 3) Start the container

```bash
docker run -d --name qdrant-local \
  -p 6333:6333 -p 6334:6334 \
  -v qdrant_storage:/qdrant/storage \
  qdrant/qdrant
```

## 4) Verify it is running

- REST API: http://localhost:6333/
- Dashboard: http://localhost:6333/dashboard
- gRPC: localhost:6334

PowerShell health check:

```powershell
Invoke-RestMethod -Uri "http://localhost:6333/"
```

## 5) Stop / start / remove

```bash
docker stop qdrant-local
docker start qdrant-local
docker rm -f qdrant-local
```

If you also want to remove persisted data:

```bash
docker volume rm qdrant_storage
```

## Security note

By default, Qdrant runs without authentication and encryption. Enable security settings for production based on the official documentation.
