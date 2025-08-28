SHELL := /bin/bash

up:
	docker compose up --build

down:
	docker compose down -v

build:
	docker compose build --no-cache

train:
	# Train inside the backend image, write artifacts into /app/app/artifacts
	docker compose run --rm backend python -m app.train.train --data /app/../data/emails_dataset_v3.csv --artifacts /app/app/artifacts

seed:
	# Seed DB directly using ORM + classifier (requires artifacts trained)
	docker compose run --rm backend python -m app.seed --data /app/../data/emails_dataset_v3.csv

fmt:
	# Placeholder for linters/formatters if added later
	@echo "No formatters configured."

.PHONY: up down build train seed fmt