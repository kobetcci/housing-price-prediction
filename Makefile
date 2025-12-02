# Makefile for Housing Price Prediction Project

.PHONY: help install test lint format clean train evaluate run-api run-ui docker-build docker-up docker-down

help:  ## Show this help message
	@echo "Housing Price Prediction - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install dependencies
	pip install -r requirements.txt

install-dev:  ## Install development dependencies
	pip install -r requirements.txt
	pip install pytest pytest-cov flake8 black mypy

test:  ## Run tests
	pytest tests/ -v --cov=src --cov-report=term-missing

test-fast:  ## Run tests without coverage
	pytest tests/ -v

lint:  ## Run linting checks
	flake8 src --max-line-length=120 --exclude=__pycache__
	mypy src --ignore-missing-imports

format:  ## Format code with black
	black src/ tests/

format-check:  ## Check code formatting
	black --check src/ tests/

clean:  ## Clean generated files
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf dist
	rm -rf build

data:  ## Generate sample data
	python src/generate_sample_data.py

preprocess:  ## Preprocess data
	python src/preprocess_data.py

train:  ## Train model
	python src/train.py

evaluate:  ## Evaluate model
	python src/evaluate.py

model-info:  ## Show model information
	python src/model_info.py

run-api:  ## Run FastAPI server
	uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload

run-ui:  ## Run Gradio UI
	python src/app.py

docker-build:  ## Build Docker image
	docker build -t housing-price-prediction .

docker-up:  ## Start Docker containers
	docker-compose up -d

docker-down:  ## Stop Docker containers
	docker-compose down

docker-logs:  ## Show Docker logs
	docker-compose logs -f

docker-rebuild:  ## Rebuild and restart Docker containers
	docker-compose down
	docker-compose build
	docker-compose up -d

pipeline:  ## Run full ML pipeline (data -> train -> evaluate)
	@echo "🚀 Starting ML Pipeline..."
	@echo "Step 1/4: Generating sample data..."
	python src/generate_sample_data.py
	@echo "Step 2/4: Preprocessing data..."
	python src/preprocess_data.py
	@echo "Step 3/4: Training model..."
	python src/train.py
	@echo "Step 4/4: Evaluating model..."
	python src/evaluate.py
	@echo "✅ Pipeline complete!"

ci:  ## Run CI checks (lint, format-check, test)
	@echo "Running CI checks..."
	make format-check
	make lint
	make test
	@echo "✅ All CI checks passed!"
