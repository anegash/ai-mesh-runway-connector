#!/bin/bash
set -e

# Deployment script for runway-api connector
# Usage: ./deploy.sh production <server-ip>

ENVIRONMENT=${1:-production}
SERVER_IP=${2}
SERVICE_NAME="runway-api"
REMOTE_DIR="/home/ubuntu/${SERVICE_NAME}"
REMOTE_USER="ubuntu"

if [ -z "$SERVER_IP" ]; then
    echo "Usage: $0 <environment> <server-ip>"
    echo "Example: $0 production ec2-35-173-103-83.compute-1.amazonaws.com"
    exit 1
fi

echo "Deploying ${SERVICE_NAME} to ${ENVIRONMENT} on ${SERVER_IP}..."

# Create backup
echo "Creating backup..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    if [ -d ${REMOTE_DIR} ]; then
        sudo cp -r ${REMOTE_DIR} ${REMOTE_DIR}.backup.$(date +%Y%m%d_%H%M%S)
    fi
"

# Create directory structure
echo "Setting up directory structure..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    mkdir -p ${REMOTE_DIR}
    mkdir -p /var/log/${SERVICE_NAME}
    sudo chown ubuntu:ubuntu /var/log/${SERVICE_NAME}
"

# Copy application files
echo "Copying application files..."
rsync -av --exclude='.git' --exclude='__pycache__' --exclude='.pytest_cache' \
    --exclude='.venv' --exclude='deploy/.env.template' \
    ./ ${REMOTE_USER}@${SERVER_IP}:${REMOTE_DIR}/

# Install Python 3.11 and Poetry if needed
echo "Setting up Python environment..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    # Install Python 3.11 if not present
    if ! command -v python3.11 &> /dev/null; then
        sudo apt update
        sudo apt install -y software-properties-common
        sudo add-apt-repository -y ppa:deadsnakes/ppa
        sudo apt update
        sudo apt install -y python3.11 python3.11-venv python3.11-dev
    fi
    
    # Install Poetry if not present
    if ! command -v poetry &> /dev/null; then
        curl -sSL https://install.python-poetry.org | python3 -
        export PATH=\"\$HOME/.local/bin:\$PATH\"
    fi
"

# Install dependencies
echo "Installing dependencies..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    cd ${REMOTE_DIR}
    export PATH=\"\$HOME/.local/bin:\$PATH\"
    poetry install --without dev
"

# Set up systemd service
echo "Setting up systemd service..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    sudo cp ${REMOTE_DIR}/deploy/${SERVICE_NAME}.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable ${SERVICE_NAME}
"

# Start/restart service
echo "Starting service..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    sudo systemctl restart ${SERVICE_NAME}
    sleep 5
    sudo systemctl status ${SERVICE_NAME} --no-pager
"

echo "Deployment completed!"
echo ""
echo "Service management commands:"
echo "  Status: ssh ${REMOTE_USER}@${SERVER_IP} 'sudo systemctl status ${SERVICE_NAME}'"
echo "  Logs:   ssh ${REMOTE_USER}@${SERVER_IP} 'sudo journalctl -u ${SERVICE_NAME} -f'"
echo "  Restart: ssh ${REMOTE_USER}@${SERVER_IP} 'sudo systemctl restart ${SERVICE_NAME}'"