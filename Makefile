.PHONY: help setup test lint seed docker-up docker-down docker-logs clean

help:
	@echo "Alpha Trading 305 - Developer Automation Commands"
	@echo "================================================="
	@echo "make setup        - Install Python dependencies"
	@echo "make test         - Run complete pytest test suite"
	@echo "make seed         - Seed database with default accounts and strategies"
	@echo "make docker-up    - Start full multi-container stack via Docker Compose"
	@echo "make docker-down  - Stop all running Docker containers"
	@echo "make docker-logs  - Stream container logs"
	@echo "make clean        - Remove caches and temporary test artifacts"

setup:
	pip install -r requirements.txt
	pip install email-validator pytest-cov

test:
	pytest tests/ -v --cov=core --cov=risk --cov=data --cov=execution

seed:
	python database/seeds/seed_data.py

docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
