.PHONY: install dev test lint format clean run

# Installation
install:
	poetry install

dev:
	poetry install --with dev

# Development server
run:
	poetry run uvicorn src.runway_api.app:app --host 0.0.0.0 --port 8000 --reload

# Testing
test:
	poetry run pytest

test-cov:
	poetry run pytest --cov=src/runway_api --cov-report=html

# Code quality
lint:
	poetry run flake8 src tests
	poetry run isort --check-only src tests

format:
	poetry run black src tests
	poetry run isort src tests

# Cleanup
clean:
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.pyc" -delete
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf .pytest_cache/

# Deployment
deploy-prod:
	./deploy/deploy.sh production

# Environment
env-template:
	cp deploy/.env.template .env