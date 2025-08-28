# Runway API Deployment

Quick deployment reference for the Runway ML connector.

## One-time Server Setup

```bash
# SSH to server and run setup
ssh ubuntu@<server-ip>
./server-setup.sh

# Edit environment with actual secrets
nano /home/ubuntu/runway-api/.env
```

## Deployment

```bash
./deploy/deploy.sh production <server-ip>
```

## Service Management

```bash
# Status
ssh ubuntu@<server> 'sudo systemctl status runway-api'

# Logs  
ssh ubuntu@<server> 'sudo journalctl -u runway-api -f'

# Restart
ssh ubuntu@<server> 'sudo systemctl restart runway-api'
```