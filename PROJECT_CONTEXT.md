# Project context

**Project:** IP-SAKTI Sahayak · **Problem:** SIH26045

Build one unified application for multilingual, preliminary and source-cited guidance on intellectual property, Ayurveda and related regulation.

## Fixed architecture

- `frontend/` and `backend/` are root-level siblings in one Git repository.
- The modular Python RAG implementation lives entirely in `backend/app/rag/` and is called through a shared `RAGService` from FastAPI application services.
- `data/` remains at the root and is the one source corpus location. Original PDFs must not be rewritten or silently discarded.
- `docs/` is the root for project-wide documentation.
- One PostgreSQL instance with pgvector holds logically separated `app`, `rag` and `evaluation` schemas. The frontend calls FastAPI only.

## Product scope

English and Hindi chat; citations from retrieved chunks; India, international and automatic jurisdiction; IPR guidance; preliminary Ayurvedic formulation classification; ABS guidance; public traditional knowledge/prior-art guidance; uncertainty and conflict handling; conversation history; source inventory and evaluation.

Do not claim restricted TKDL access, official status for AI translations, treaty ratification/entry into force, verified citations based solely on file presence, or binding legal conclusions.

## Mandatory disclaimer

"Information provided by IP-SAKTI Sahayak is for preliminary educational and informational purposes only. It does not constitute legal advice or a binding regulatory determination."

## Critical engineering rules

- No fabricated content, source details, versions or metrics.
- Keep source PDFs unchanged; generated text/chunks go under `data/processed/`.
- Database credentials and Gemini API keys stay in environment files, never in frontend code or Git.
- Document mappings derived from names are candidates only until content review.
- Legal answer generation requires retrieved, version-reviewed evidence. Unknown or conflicting evidence must lead to transparent abstention.
- Use one local PostgreSQL instance; no microservices or duplicate corpus copies.

See `docs/` for working architecture, operating and evaluation details.
