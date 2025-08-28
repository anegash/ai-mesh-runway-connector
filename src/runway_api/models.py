from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from enum import Enum


class RunwayCredentials(BaseModel):
    api_token: str = Field(..., description="Runway ML API token")


class TaskType(str, Enum):
    TEXT_TO_IMAGE = "text_to_image"
    IMAGE_TO_IMAGE = "image_to_image"
    TEXT_TO_VIDEO = "text_to_video"
    IMAGE_TO_VIDEO = "image_to_video"


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class GenerateImageRequest(BaseModel):
    prompt: str = Field(..., description="Text prompt for image generation")
    model: str = Field(default="gen3a_turbo", description="Model to use for generation")
    width: Optional[int] = Field(default=1280, description="Image width")
    height: Optional[int] = Field(default=768, description="Image height")
    num_outputs: Optional[int] = Field(default=1, description="Number of images to generate")
    guidance_scale: Optional[float] = Field(default=7.5, description="Guidance scale")
    seed: Optional[int] = Field(default=None, description="Random seed for reproducibility")
    credentials: RunwayCredentials = Field(..., description="Runway ML credentials")


class GenerateVideoRequest(BaseModel):
    prompt: str = Field(..., description="Text prompt for video generation")
    model: str = Field(default="gen3a_turbo", description="Model to use for generation")
    duration: Optional[int] = Field(default=10, description="Video duration in seconds")
    width: Optional[int] = Field(default=1280, description="Video width")
    height: Optional[int] = Field(default=768, description="Video height")
    guidance_scale: Optional[float] = Field(default=7.5, description="Guidance scale")
    seed: Optional[int] = Field(default=None, description="Random seed for reproducibility")
    image_prompt: Optional[str] = Field(default=None, description="Base64 encoded image for image-to-video")
    credentials: RunwayCredentials = Field(..., description="Runway ML credentials")


class TaskResponse(BaseModel):
    id: str = Field(..., description="Task ID")
    status: TaskStatus = Field(..., description="Task status")
    progress: Optional[float] = Field(default=None, description="Task progress (0-1)")
    output: Optional[List[str]] = Field(default=None, description="Generated content URLs")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    created_at: str = Field(..., description="Task creation timestamp")
    started_at: Optional[str] = Field(default=None, description="Task start timestamp")
    completed_at: Optional[str] = Field(default=None, description="Task completion timestamp")


class GetTaskRequest(BaseModel):
    task_id: str = Field(..., description="Task ID to retrieve")
    credentials: RunwayCredentials = Field(..., description="Runway ML credentials")


class ListTasksRequest(BaseModel):
    limit: Optional[int] = Field(default=25, description="Maximum number of tasks to return")
    offset: Optional[int] = Field(default=0, description="Number of tasks to skip")
    status: Optional[TaskStatus] = Field(default=None, description="Filter by task status")
    credentials: RunwayCredentials = Field(..., description="Runway ML credentials")


class ListTasksResponse(BaseModel):
    tasks: List[TaskResponse] = Field(..., description="List of tasks")
    total: int = Field(..., description="Total number of tasks")
    limit: int = Field(..., description="Limit used in query")
    offset: int = Field(..., description="Offset used in query")


class CancelTaskRequest(BaseModel):
    task_id: str = Field(..., description="Task ID to cancel")
    credentials: RunwayCredentials = Field(..., description="Runway ML credentials")


class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(default=None, description="Detailed error information")