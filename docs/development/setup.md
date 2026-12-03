# Development setup

## Required tools

- Windows 10/11, Python 3.11+, Node.js 20+, npm, Docker Desktop.
- Internet access for pip/npm, model download and Groq API.
- OCR: Tesseract 5 with `eng` and `hin` language data. On Windows, place trained data in `.cache/tesseract/tessdata` or set `TESSERACT_TESSDATA_DIR`; OCR runs page-by-page through PyMuPDF and leaves source PDFs untouched.

The frontend package uses Next.js 16.4 with React 19.2 and Tailwind CSS 4. The Next.js 16 release requires Node.js 20.9 or newer. Groq is the default provider. Set `GROQ_API_KEY` in `backend/.env`; set `GROQ_MODEL` to a model available to your key. The example uses `openai/gpt-oss-20b`.

## Start the app

From project root, start PostgreSQL: `docker compose up -d postgres`. The PostgreSQL volume persists across restarts. Then follow the commands in root `README.md` to create `backend/.venv`, install requirements, copy `backend/.env.example` to `.env`, and set `GROQ_API_KEY`.

From `backend/`, run `alembic upgrade head`, then `uvicorn app.main:app --reload`. From `frontend/`, copy `.env.example` to `.env.local`, run `npm install`, then `npm run dev`.

No secrets belong in Git or frontend environment variables except the public API base URL. The frontend only uses `NEXT_PUBLIC_API_BASE_URL`; LLM and database credentials remain backend-only.

## Corpus workflow

From `backend/`:

```powershell
python -m scripts.audit_corpus
python -m scripts.build_corpus_reports
python -m scripts.check_database
python -m scripts.ingest_documents
```

Ingestion requires complete dependencies and source metadata. The blank metadata template creates `UNVERIFIED` documents by default. A project-owner signoff using `review_status=VERIFIED` and `review_basis=USER_CONFIRMED_OFFICIAL_DOWNLOAD` is preserved even when descriptive metadata fields are incomplete. OCR-derived text is embedded directly from flagged pages; source PDFs stay unchanged. Documents with remaining unreadable pages are indexed as partial and retain the unresolved page list in metadata.

## Current host limitations

During initial setup Docker Desktop's Linux engine was not running, PyPI was unreachable, and no frontend dependencies were installed. Therefore the app could not be started or integrated end-to-end at that time. Run the commands locally after enabling Docker/network; do not treat this note as a current test result.
