.PHONY: help setup build up down restart logs test clean format lint

help:
	@echo "Modern Grocy - Available Commands"
	@echo ""
	@echo "  make setup      - Initial setup (create config files)"
	@echo "  make build      - Build Docker images"
	@echo "  make up         - Start all services"
	@echo "  make down       - Stop all services"
	@echo "  make restart    - Restart all services"
	@echo "  make logs       - View logs"
	@echo "  make test       - Run tests"
	@echo "  make format     - Format Python code with Black"
	@echo "  make lint       - Run linters"
	@echo "  make clean      - Remove containers and volumes"
	@echo ""

setup:
	@echo "Running setup..."
	@chmod +x setup.sh
	@./setup.sh

build:
	docker-compose build

up:
	docker-compose up -d
	@echo ""
	@echo "Services started!"
	@echo "Modern Grocy: http://localhost:5000"
	@echo "Grocy Admin:  http://localhost:9283"

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

logs-grocy:
	docker-compose logs -f grocy

logs-modern:
	docker-compose logs -f modern-grocy

test:
	pytest --cov=app --cov-report=term-missing

test-verbose:
	pytest -v --cov=app --cov-report=html

format:
	black app/ tests/

lint:
	flake8 app/ tests/

clean:
	docker-compose down -v
	@echo "All containers and volumes removed"

install:
	pip install -r requirements.txt

dev:
	python main.py

shell-grocy:
	docker-compose exec grocy sh

shell-modern:
	docker-compose exec modern-grocy sh
