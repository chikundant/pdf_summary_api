# PDF Summary API

A small FastAPI + Gradio service that summarises PDFs (up to 50 MB / 100 pages) using OpenAI. It extracts text and tables with `pymupdf4llm`, OCRs scanned pages automatically, describes embedded figures via `gpt-4o-mini` vision, then runs a LangGraph map-reduce summariser. Results are stored in Postgres and the last 5 uploads are shown in a history table.

## Requirements

- Docker + Docker Compose
- An `OPENAI_API_KEY`

## Run with Docker

1. Copy the env template and add your key:

   ```bash
   cp example.env .env
   # edit .env and set OPENAI_API_KEY
   ```

2. Start the stack:

   ```bash
   make run
   ```

   This builds and runs `app` (FastAPI on `:8000`) and `db` (Postgres 15 on host `:5434`).

3. Run migrations
   
   ```bash
   make migrations-up
   ```

4. Stop with `make stop`. Follow logs with `make logs-app`.

## Access

- **UI (Gradio):** http://localhost:8000/
- **REST API:**
  - `POST /api/upload` — multipart PDF upload, returns the summary
  - `GET /api/history` — last 5 documents
- **API docs (Swagger):** http://localhost:8000/docs
