from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import os
from dotenv import load_dotenv

from .models import (
    GenerateImageRequest, GenerateVideoRequest, TaskResponse,
    GetTaskRequest, ListTasksRequest, ListTasksResponse,
    CancelTaskRequest, ErrorResponse
)
from .client import RunwayClient
from .auth import verify_mesh_token

load_dotenv()

logging.basicConfig(level=getattr(logging, os.getenv("LOG_LEVEL", "INFO")))
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Runway API connector")
    yield
    logger.info("Shutting down Runway API connector")


app = FastAPI(
    title="Runway ML API Connector",
    description="AI Mesh connector for Runway ML generative AI services",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "runway-api"}


@app.post("/generate/image", response_model=TaskResponse)
async def generate_image(
    request: GenerateImageRequest,
    token: str = Depends(verify_mesh_token)
):
    """Generate images using Runway ML."""
    try:
        client = RunwayClient(request.credentials)
        
        task = await client.generate_image(
            prompt=request.prompt,
            model=request.model,
            width=request.width,
            height=request.height,
            num_outputs=request.num_outputs,
            guidance_scale=request.guidance_scale,
            seed=request.seed
        )
        
        return task
        
    except Exception as e:
        logger.error(f"Error generating image: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate image: {str(e)}"
        )


@app.post("/generate/video", response_model=TaskResponse)
async def generate_video(
    request: GenerateVideoRequest,
    token: str = Depends(verify_mesh_token)
):
    """Generate videos using Runway ML."""
    try:
        client = RunwayClient(request.credentials)
        
        task = await client.generate_video(
            prompt=request.prompt,
            model=request.model,
            duration=request.duration,
            width=request.width,
            height=request.height,
            guidance_scale=request.guidance_scale,
            seed=request.seed,
            image_prompt=request.image_prompt
        )
        
        return task
        
    except Exception as e:
        logger.error(f"Error generating video: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate video: {str(e)}"
        )


@app.post("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    request: GetTaskRequest,
    token: str = Depends(verify_mesh_token)
):
    """Get status and results of a specific task."""
    try:
        if request.task_id != task_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Task ID mismatch"
            )
        
        client = RunwayClient(request.credentials)
        task = await client.get_task(task_id)
        
        return task
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting task {task_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get task: {str(e)}"
        )


@app.post("/tasks", response_model=ListTasksResponse)
async def list_tasks(
    request: ListTasksRequest,
    token: str = Depends(verify_mesh_token)
):
    """List tasks with optional filtering."""
    try:
        client = RunwayClient(request.credentials)
        
        tasks = await client.list_tasks(
            limit=request.limit,
            offset=request.offset,
            status=request.status
        )
        
        return tasks
        
    except Exception as e:
        logger.error(f"Error listing tasks: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tasks: {str(e)}"
        )


@app.post("/tasks/{task_id}/cancel", response_model=TaskResponse)
async def cancel_task(
    task_id: str,
    request: CancelTaskRequest,
    token: str = Depends(verify_mesh_token)
):
    """Cancel a running task."""
    try:
        if request.task_id != task_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Task ID mismatch"
            )
        
        client = RunwayClient(request.credentials)
        task = await client.cancel_task(task_id)
        
        return task
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling task {task_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel task: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {str(exc)}")
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Internal server error"
    )