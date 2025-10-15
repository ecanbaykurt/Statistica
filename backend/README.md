# Statistica Backend

FastAPI backend for Statistica: a class-focused AI tutor with multi-method file ingestion, automated comparison against teacher materials, Hugging Face semantic parsing, and a personalized GPT-4o-mini chat.

## Run locally

```bash
cd backend
# If Python isn't available in the environment, use Docker
docker build -t statistica-backend .
docker run --rm -p 8000:8000 --env-file .env.example -v $(pwd)/../data:/workspace/data -v $(pwd)/../lecture_materials:/workspace/lecture_materials statistica-backend

# Or with local Python (if available):
python -m venv .venv && source .venv/bin/activate || true
pip install -U pip
pip install poetry
poetry install
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Env

Create `.env` in `backend/`:

```
SECRET_KEY=change-me
GCP_PROJECT=your-project
GCS_BUCKET=your-bucket
BIGQUERY_DATASET=statistica
OPENAI_API_KEY=sk-...
HF_TOKEN=hf_...
```

## Endpoints
- `POST /auth/token`: get JWT
- `POST /upload`: upload files (`upload_method` in {web_upload,email_upload})
- `GET /files`: list user files
- `GET /report/{file_name}`: get comparison report JSON
- `POST /chat`: ask course-aligned chat question

## Docker

```bash
docker build -t statistica-backend .
docker run --rm -p 8000:8000 \
  --env-file .env.example \
  -v $(pwd)/../data:/workspace/data \
  -v $(pwd)/../lecture_materials:/workspace/lecture_materials \
  statistica-backend
```

## Notes
- Storage uses local filesystem for prototype; replace with GCS client in `app/services/storage.py`.
- Gmail ingestion worker is planned in `app/email_ingestion/`.
