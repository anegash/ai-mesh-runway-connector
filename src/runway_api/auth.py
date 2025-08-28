from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
from typing import Optional

security = HTTPBearer()


def verify_mesh_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Verify the AI Mesh bearer token."""
    expected_token = os.getenv("MESH_BEARER_SECRET")
    
    if not expected_token:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="MESH_BEARER_SECRET not configured"
        )
    
    if credentials.credentials != expected_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )
    
    return credentials.credentials