import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import os

os.environ["MESH_BEARER_SECRET"] = "test-secret"

from src.runway_api.app import app
from src.runway_api.models import TaskResponse, TaskStatus


client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "runway-api"}


def test_unauthorized_request():
    response = client.post("/generate/image", json={
        "prompt": "test",
        "credentials": {"api_token": "test"}
    })
    assert response.status_code == 401


@patch('src.runway_api.client.RunwayClient.generate_image')
def test_generate_image_success(mock_generate):
    mock_task = TaskResponse(
        id="test-task-123",
        status=TaskStatus.PENDING,
        created_at="2023-01-01T00:00:00Z"
    )
    mock_generate.return_value = mock_task
    
    response = client.post(
        "/generate/image",
        json={
            "prompt": "A beautiful sunset",
            "model": "gen3a_turbo",
            "credentials": {"api_token": "test-token"}
        },
        headers={"Authorization": "Bearer test-secret"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "test-task-123"
    assert data["status"] == "PENDING"


@patch('src.runway_api.client.RunwayClient.generate_video')
def test_generate_video_success(mock_generate):
    mock_task = TaskResponse(
        id="test-video-123",
        status=TaskStatus.PENDING,
        created_at="2023-01-01T00:00:00Z"
    )
    mock_generate.return_value = mock_task
    
    response = client.post(
        "/generate/video",
        json={
            "prompt": "A flowing river",
            "model": "gen3a_turbo",
            "duration": 10,
            "credentials": {"api_token": "test-token"}
        },
        headers={"Authorization": "Bearer test-secret"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "test-video-123"
    assert data["status"] == "PENDING"