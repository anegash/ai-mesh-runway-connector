# Runway API Deployment Guide

This document provides detailed deployment instructions for the Runway ML connector service.

## Overview

The Runway API connector integrates with Runway ML's generative AI services, supporting:
- Text-to-image generation
- Text-to-video generation  
- Image-to-video generation
- Task management (status, cancellation, listing)

## Architecture

- **Framework**: FastAPI with async/await
- **Authentication**: Bearer token (AI Mesh) + per-request Runway credentials
- **Deployment**: Ubuntu EC2 with systemd service management
- **Python**: 3.11+ with Poetry dependency management

## Credential Management

### Server-Side Credentials (Minimal)
Only stored on the server in `/home/ubuntu/runway-api/.env`:

```bash
# Required: AI Mesh authentication
MESH_BEARER_SECRET=your_actual_mesh_secret_here

# Optional: Environment and logging
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### Per-Request Credentials
Runway ML API tokens are provided with each request:

```json
{
  "prompt": "A beautiful landscape",
  "model": "gen3a_turbo",
  "credentials": {
    "api_token": "your_runway_api_token_here"
  }
}
```

## API Endpoints

### Image Generation
```bash
POST /generate/image
Authorization: Bearer {MESH_BEARER_SECRET}
Content-Type: application/json

{
  "prompt": "A serene mountain lake at sunrise",
  "model": "gen3a_turbo",
  "width": 1280,
  "height": 768,
  "num_outputs": 1,
  "guidance_scale": 7.5,
  "seed": 12345,
  "credentials": {
    "api_token": "your_runway_token"
  }
}
```

### Video Generation
```bash
POST /generate/video
Authorization: Bearer {MESH_BEARER_SECRET}
Content-Type: application/json

{
  "prompt": "Ocean waves crashing on a beach",
  "model": "gen3a_turbo",
  "duration": 10,
  "width": 1280,
  "height": 768,
  "guidance_scale": 7.5,
  "image_prompt": "base64_encoded_image_data",
  "credentials": {
    "api_token": "your_runway_token"
  }
}
```

### Task Management
```bash
# Get task status
POST /tasks/{task_id}
{
  "task_id": "task_123",
  "credentials": {"api_token": "your_runway_token"}
}

# List tasks
POST /tasks
{
  "limit": 25,
  "offset": 0,
  "status": "RUNNING",
  "credentials": {"api_token": "your_runway_token"}
}

# Cancel task
POST /tasks/{task_id}/cancel
{
  "task_id": "task_123",
  "credentials": {"api_token": "your_runway_token"}
}
```

## Deployment Process

### 1. Server Preparation
```bash
# SSH to target server
ssh ubuntu@ec2-35-173-103-83.compute-1.amazonaws.com

# Run one-time setup
curl -sSL https://raw.githubusercontent.com/your-org/runway-api/main/deploy/server-setup.sh | bash

# Configure environment
nano /home/ubuntu/runway-api/.env
# Add actual MESH_BEARER_SECRET value

chmod 600 /home/ubuntu/runway-api/.env
```

### 2. Deploy Application
```bash
# From local development machine
./deploy/deploy.sh production ec2-35-173-103-83.compute-1.amazonaws.com
```

### 3. Verify Deployment
```bash
# Check service status
ssh ubuntu@ec2-35-173-103-83.compute-1.amazonaws.com 'sudo systemctl status runway-api'

# View logs
ssh ubuntu@ec2-35-173-103-83.compute-1.amazonaws.com 'sudo journalctl -u runway-api -f'

# Test health endpoint
curl http://ec2-35-173-103-83.compute-1.amazonaws.com:8000/health
```

## Development

### Local Setup
```bash
# Install dependencies
make install

# Run development server
make run

# Run tests
make test

# Format code
make format

# Lint code
make lint
```

### Environment Variables for Development
```bash
# Create local environment file
make env-template

# Edit with development values
nano .env
```

## Service Management

### Logs
```bash
# Real-time logs
ssh ubuntu@{server} 'sudo journalctl -u runway-api -f'

# Recent logs
ssh ubuntu@{server} 'sudo journalctl -u runway-api -n 100'

# Error logs only
ssh ubuntu@{server} 'sudo journalctl -u runway-api -p err'
```

### Service Control
```bash
# Restart service
ssh ubuntu@{server} 'sudo systemctl restart runway-api'

# Stop service
ssh ubuntu@{server} 'sudo systemctl stop runway-api'

# Start service
ssh ubuntu@{server} 'sudo systemctl start runway-api'

# Disable auto-start
ssh ubuntu@{server} 'sudo systemctl disable runway-api'
```

## Monitoring

### Health Check
```bash
curl -f http://{server}:8000/health || echo "Service unhealthy"
```

### Performance Metrics
```bash
# Memory usage
ssh ubuntu@{server} 'ps aux | grep runway-api'

# Service logs for errors
ssh ubuntu@{server} 'sudo journalctl -u runway-api --since "1 hour ago" -p err'
```

## Troubleshooting

### Common Issues

1. **Service won't start**
   - Check environment file permissions: `ls -la /home/ubuntu/runway-api/.env`
   - Verify MESH_BEARER_SECRET is set: `sudo systemctl status runway-api`

2. **Authentication errors**  
   - Verify MESH_BEARER_SECRET matches AI Mesh configuration
   - Check request headers include `Authorization: Bearer {token}`

3. **Runway API errors**
   - Verify user-provided API tokens are valid
   - Check Runway ML service status
   - Review request payload format

4. **Performance issues**
   - Monitor memory usage and restart if needed
   - Check for hanging HTTP requests in logs
   - Verify network connectivity to Runway ML APIs

### Log Analysis
```bash
# Find authentication errors
ssh ubuntu@{server} 'sudo journalctl -u runway-api | grep "401\|unauthorized"'

# Find Runway API errors
ssh ubuntu@{server} 'sudo journalctl -u runway-api | grep "Runway API error"'

# Monitor request patterns
ssh ubuntu@{server} 'sudo journalctl -u runway-api -f | grep "POST\|GET"'
```

## Security Notes

- Never commit API tokens or secrets to version control
- Server environment file should have 600 permissions
- Regularly rotate MESH_BEARER_SECRET
- Monitor for unauthorized API usage patterns
- User credentials are never stored server-side