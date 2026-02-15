param(
    [string]$Image = "qdrant/qdrant",
    [string]$ContainerName = "qdrant-local",
    [string]$VolumeName = "qdrant_storage"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker CLI is not available. Install Docker Desktop and ensure docker is in PATH."
}

Write-Host "Pulling Docker image: $Image"
docker pull $Image

Write-Host "Ensuring Docker volume exists: $VolumeName"
docker volume create $VolumeName | Out-Null

$existingContainerId = docker ps -aq -f "name=^$ContainerName$"
if ($existingContainerId) {
    $isRunning = docker ps -q -f "name=^$ContainerName$"
    if ($isRunning) {
        Write-Host "Container '$ContainerName' is already running."
        exit 0
    }

    Write-Host "Starting existing container: $ContainerName"
    docker start $ContainerName | Out-Null
}
else {
    Write-Host "Creating and starting container: $ContainerName"
    docker run -d --name $ContainerName `
        -p 6333:6333 -p 6334:6334 `
        -v "${VolumeName}:/qdrant/storage" `
        $Image | Out-Null
}

Write-Host "Qdrant is available at:"
Write-Host "- REST API: http://localhost:6333/"
Write-Host "- Dashboard: http://localhost:6333/dashboard"
Write-Host "- gRPC: localhost:6334"
