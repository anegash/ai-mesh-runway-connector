#!/bin/bash
set -e

# One-time server setup script for runway-api
# Run this once on a new server before first deployment

SERVICE_NAME="runway-api"
SERVER_DIR="/home/ubuntu/${SERVICE_NAME}"

echo "Setting up server for ${SERVICE_NAME}..."

# Create service directory
mkdir -p ${SERVER_DIR}

# Create environment file with placeholder
cat > ${SERVER_DIR}/.env << 'EOF'
# Server-side environment variables
# IMPORTANT: Fill in actual values

# Required: AI Mesh authentication secret
MESH_BEARER_SECRET=your_actual_mesh_bearer_secret_here

# Optional: Environment setting
ENVIRONMENT=production

# Optional: Logging level  
LOG_LEVEL=INFO
EOF

# Set secure permissions
chmod 600 ${SERVER_DIR}/.env

echo ""
echo "Server setup complete!"
echo ""
echo "IMPORTANT: Edit the environment file with actual secrets:"
echo "  nano ${SERVER_DIR}/.env"
echo ""
echo "After updating .env, you can deploy with:"
echo "  ./deploy/deploy.sh production <server-ip>"