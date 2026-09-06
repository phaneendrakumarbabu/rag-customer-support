.PHONY: install ingest run eval test frontend clean

# Install Python backend dependencies
install:
	pip install -e ".[dev]"

# Ingest seed documents into Qdrant + BM25
ingest:
	python -m src.ingestion.index_builder

# Start backend dev server
run:
	uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# Run evaluation harness
eval:
	python -m src.evaluation.run_eval

# Run all tests
test:
	pytest -q

# Install + start frontend
frontend:
	cd frontend && npm install && npm run dev

# Start Qdrant via Docker
qdrant:
	docker-compose up -d qdrant

# Full local setup (no Docker)
setup: install ingest

# Clean generated artifacts
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
