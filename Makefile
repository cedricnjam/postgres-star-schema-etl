.PHONY: install test lint up schema etl down
install:
	pip install -e ".[dev]"
test:
	pytest
lint:
	ruff check .
up:
	docker compose up -d --wait
schema:
	python -m music_etl.create_tables
etl:
	python -m music_etl.etl --data-dir data
down:
	docker compose down -v
