# Development setup

## Required tools

- Windows 10/11, Python 3.11+, Node.js 20+, npm, Docker Desktop.
- Internet access for pip/npm, model download and Gemini API.
- Optional OCR: OCRmyPDF plus Tesseract English and Hindi language data.

The frontend package uses Next.js 16.4 with React 19.2 and Tailwind CSS 4. The Next.js 16 release requires Node.js 20.9 or newer. Gemini's default model ID is configurable (`GEMINI_MODEL`); the current example uses `gemini-3.5-flash`. Confirm model availability for the Google AI project before use.

## Start the app

From project root, start PostgreSQL: `docker compose up -d postgres`. The PostgreSQL volume persists across restarts. Then follow the commands in root `README.md` to create `backend/.venv`, install requirements, copy `backend/.env.example` to `.env`, and set `GEMINI_API_KEY` when available.

From `backend/`, run `alembic upgrade head`, then `uvicorn app.main:app --reload`. From `frontend/`, copy `.env.example` to `.env.local`, run `npm install`, then `npm run dev`.

No secrets belong in Git or frontend environment variables except the public API base URL. The frontend only uses `NEXT_PUBLIC_API_BASE_URL`; Gemini and database access remain backend-only.

## Corpus workflow

From `backend/`:

```powershell
python -m scripts.audit_corpus
python -m scripts.build_corpus_reports
python -m scripts.check_database
python -m scripts.ingest_documents
```

Ingestion requires complete dependencies and source metadata. The current blank metadata template deliberately creates `UNVERIFIED` documents, so RAG generation will abstain until human source review is recorded. OCR outputs go under `data/processed/ocr/`; source PDFs stay unchanged.

## Current host limitations

During initial setup Docker Desktop's Linux engine was not running, PyPI was unreachable, and no frontend dependencies were installed. Therefore the app could not be started or integrated end-to-end at that time. Run the commands locally after enabling Docker/network; do not treat this note as a current test result.
