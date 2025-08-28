import httpx
from typing import Dict, Any, Optional, List
from .models import (
    RunwayCredentials, TaskResponse, TaskStatus, TaskType,
    ListTasksResponse, ErrorResponse
)
import logging

logger = logging.getLogger(__name__)


class RunwayClient:
    def __init__(self, credentials: RunwayCredentials):
        self.api_token = credentials.api_token
        self.base_url = "https://api.runwayml.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
    
    async def generate_image(
        self,
        prompt: str,
        model: str = "gen3a_turbo",
        width: int = 1280,
        height: int = 768,
        num_outputs: int = 1,
        guidance_scale: float = 7.5,
        seed: Optional[int] = None
    ) -> TaskResponse:
        payload = {
            "taskType": TaskType.TEXT_TO_IMAGE,
            "internal": False,
            "options": {
                "promptText": prompt,
                "model": model,
                "width": width,
                "height": height,
                "num_outputs": num_outputs,
                "guidance_scale": guidance_scale,
                "seed": seed
            }
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/tasks",
                json=payload,
                headers=self.headers,
                timeout=30.0
            )
            
            if response.status_code != 200:
                logger.error(f"Runway API error: {response.status_code} - {response.text}")
                response.raise_for_status()
            
            data = response.json()
            return TaskResponse(**data)
    
    async def generate_video(
        self,
        prompt: str,
        model: str = "gen3a_turbo",
        duration: int = 10,
        width: int = 1280,
        height: int = 768,
        guidance_scale: float = 7.5,
        seed: Optional[int] = None,
        image_prompt: Optional[str] = None
    ) -> TaskResponse:
        task_type = TaskType.IMAGE_TO_VIDEO if image_prompt else TaskType.TEXT_TO_VIDEO
        
        payload = {
            "taskType": task_type,
            "internal": False,
            "options": {
                "promptText": prompt,
                "model": model,
                "duration": duration,
                "width": width,
                "height": height,
                "guidance_scale": guidance_scale,
                "seed": seed
            }
        }
        
        if image_prompt:
            payload["options"]["promptImage"] = image_prompt
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/tasks",
                json=payload,
                headers=self.headers,
                timeout=30.0
            )
            
            if response.status_code != 200:
                logger.error(f"Runway API error: {response.status_code} - {response.text}")
                response.raise_for_status()
            
            data = response.json()
            return TaskResponse(**data)
    
    async def get_task(self, task_id: str) -> TaskResponse:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/tasks/{task_id}",
                headers=self.headers,
                timeout=30.0
            )
            
            if response.status_code != 200:
                logger.error(f"Runway API error: {response.status_code} - {response.text}")
                response.raise_for_status()
            
            data = response.json()
            return TaskResponse(**data)
    
    async def list_tasks(
        self,
        limit: int = 25,
        offset: int = 0,
        status: Optional[TaskStatus] = None
    ) -> ListTasksResponse:
        params = {
            "limit": limit,
            "offset": offset
        }
        if status:
            params["status"] = status.value
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/tasks",
                params=params,
                headers=self.headers,
                timeout=30.0
            )
            
            if response.status_code != 200:
                logger.error(f"Runway API error: {response.status_code} - {response.text}")
                response.raise_for_status()
            
            data = response.json()
            return ListTasksResponse(**data)
    
    async def cancel_task(self, task_id: str) -> TaskResponse:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/tasks/{task_id}/cancel",
                headers=self.headers,
                timeout=30.0
            )
            
            if response.status_code != 200:
                logger.error(f"Runway API error: {response.status_code} - {response.text}")
                response.raise_for_status()
            
            data = response.json()
            return TaskResponse(**data)