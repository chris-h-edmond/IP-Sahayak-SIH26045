# IP-SAKTI Sahayak — Project Context and Status

**Status snapshot:** 30 November 2026  
**Project:** IP-SAKTI Sahayak · SIH problem statement SIH26045  
**Purpose of this brief:** A repository-grounded handoff describing the product, workflow, implemented surfaces, and known gaps. It reflects files and documentation in this workspace; it is not a claim that the software has been independently run or validated end to end.

## 1. Project at a glance

IP-SAKTI Sahayak is a multilingual assistant intended to give preliminary, source-cited educational guidance on intellectual property, Ayurveda and food regulation, biodiversity access and benefit sharing (ABS), and related international instruments. It is designed as one web application backed by a retrieval-augmented generation (RAG) service.

The central product rule is evidence first: the application should use retrieved passages from its indexed source corpus, expose the source and passage details, and state uncertainty or abstain when the evidence is missing, unreviewed, conflicting, or insufficient. It is not a legal decision maker.

> Information provided by IP-SAKTI Sahayak is for preliminary educational and informational purposes only. It does not constitute legal advice or a binding regulatory determination.

## 2. Intended users and problem

The project targets people who need an accessible first orientation across legal and regulatory material, including students, researchers, entrepreneurs, practitioners, and people working with Ayurveda or biological resources. Relevant questions can cross Indian statutes and rules, international treaties, official guidance, and traditional knowledge or prior-art concerns.

The intended value is to make a first research step easier: ask in English or Hindi, choose India, international, or automatic jurisdiction handling, receive an answer with passages to inspect, and see when the source set does not justify a conclusion.

## 3. Product scope

The stated product scope includes:

- English and Hindi chat, with automatic language detection/selection.
- India, international, and automatic jurisdiction selection.
- Preliminary guidance across patents, trademarks, geographical indications, copyright, industrial designs, plant varieties, traditional knowledge/prior art, Ayurveda and Ayurveda Aahara, and biodiversity/ABS.
- Citations tied to retrieved document chunks, including provision, page, source metadata and excerpt where available.
- Explicit uncertainty, conflict handling, abstention, and a persistent disclaimer.
- A preliminary Ayurvedic formulation classification flow that asks for product facts and identifies missing information.
- Conversation persistence and history.
- A source inventory API, feedback API, corpus audit, and evaluation scaffolding.

These are product goals with varying implementation depth. A listed subject area or source file does not by itself prove that the system can answer it reliably.

## 4. Architecture

```text
Browser (Next.js)
    │ JSON over HTTP
    ▼
FastAPI v1 routes → application services → shared RAGService
                                      │
                                      ├─ PostgreSQL: app, rag, evaluation schemas
                                      ├─ pgvector embeddings and full-text search
                                      └─ configurable LLM provider (Groq default)

data/raw PDFs → validation/extraction/OCR → cleaning/section-aware chunks
            → multilingual embeddings → PostgreSQL/pgvector index
```

- **Frontend:** Next.js App Router, React, TypeScript and Tailwind CSS. It calls FastAPI; it does not connect directly to the database or the LLM provider.
- **Backend:** FastAPI routes delegate to application services. Chat and formulation classification share the same `RAGService` and evidence/citation pipeline.
- **Storage:** One PostgreSQL instance with pgvector. The intended logical separation is `app`, `rag`, and `evaluation` schemas. Conversation/message/feedback data are application records; documents, chunks and embeddings form the knowledge index.
- **Source corpus:** Original PDFs live under root `data/raw/`. Ingestion-derived text, audit reports and other generated material live under `data/processed/`; source PDFs are not rewritten.
- **LLM:** Groq is configured as the default; Gemini is an optional provider. Provider keys are backend-only environment variables.
- **Embeddings:** `intfloat/multilingual-e5-base`, with query/passage prefixes and 768-dimensional vectors. Model files are downloaded and cached locally.
- **OCR:** PyMuPDF extraction with Tesseract page OCR for low-text/scanned pages; English and Hindi language data are required.
- **Runtime shape:** Current architecture is synchronous SQLAlchemy and synchronous API endpoints, suitable for a small local MVP. Production load, latency and scaling have not been measured.

## 5. End-to-end workflows

### 5.1 Corpus preparation and ingestion

1. Put original PDFs in `data/raw/` and maintain descriptive/review metadata in `data/metadata/metadata.csv` and related inventory/mapping files.
2. Audit the files for PDF validity, duplicates, selectable text, OCR needs and likely coverage. Filename-derived feature mappings are explicitly heuristic and pending content verification.
3. Ingestion scans PDFs, hashes the bytes, validates the PDFs, extracts text page by page, and applies OCR only where selectable text is too sparse. Per-file and unresolved-page information is retained; originals remain unchanged.
4. The pipeline normalizes text, recognizes legal provision headings where possible, and chunks around paragraph/sentence/word boundaries. The documented target is about 350 tokens, maximum 480, with overlap up to 80 tokens when it fits. Oversized OCR runs are split.
5. The multilingual embedding provider creates normalized embeddings and the backend writes document/chunk metadata and vectors to PostgreSQL/pgvector. Ingestion is intended to be incremental by SHA-256; partial documents can be retried with `--retry-partial`.
6. Corpus audit reports and ingestion logs should be reviewed before relying on the index. Index rebuild is a separate, explicit maintenance operation.

### 5.2 Chat question to answer

1. The user enters a question and chooses language and jurisdiction, or leaves either on automatic. The frontend sends the question and optional conversation ID to `POST /api/v1/chat`.
2. The backend loads recent conversation turns when applicable. A small follow-up heuristic may prepend the last user question for references such as “what about…”; history is context only, never legal evidence.
3. Keyword-based query classification and scope checks identify a broad topic/language/jurisdiction. Out-of-scope questions are answered with a controlled abstention.
4. Retrieval combines PostgreSQL full-text search and pgvector semantic search using Reciprocal Rank Fusion. Explicit provision references can trigger a direct lookup; jurisdiction filtering is applied before ranking. The docs note that unknown-jurisdiction chunks can remain candidates.
5. Evidence validation checks that selected source records are sufficiently reviewed. Empty, unverified, conflicting or inadequate results produce a reasoned abstention. Partially supported results exclude unverified passages from the generated response.
6. If usable evidence exists, the configured LLM receives the question and selected excerpts with instructions to treat excerpts as untrusted data and cite using exact markers such as `[C1]`.
7. Citation markers are checked against the retrieved set. If generation fails or omits valid markers, the service tries a query-matched extractive fallback from a retrieved excerpt and attaches a server-built citation. It abstains if it cannot safely select a sentence.
8. The response returns answer, evidence status, topic, language, jurisdiction, citations, abstention state and disclaimer. Conversation messages are persisted. The frontend renders expandable citations and offers a copy-answer action.

### 5.3 Formulation classification

1. The user enters available product facts: ingredients, botanical names, quantities/proportions, dosage form, intended use, claims, classical reference and manufacturing details.
2. The backend checks required fact groups. If information is missing, it returns `UNCERTAIN_INSUFFICIENT_INFORMATION`, a list of missing items, and no unsupported category.
3. With sufficient facts, the service builds a classification query and sends it through the same RAG retrieval, evidence validation and citation pipeline, scoped to India.
4. The model is constrained to a fixed set of preliminary categories. If the answer is unsupported, abstained, or does not contain an allowed category marker, the result remains uncertain.
5. The UI shows the preliminary category, reasoning, missing facts, citations and disclaimer. It does not issue a binding determination.

### 5.4 Maintenance and evaluation workflow

The documented local operating sequence is: start PostgreSQL, apply Alembic migrations, start FastAPI, start Next.js, audit corpus, build audit reports, check database, and ingest documents. Evaluation uses a draft CSV of questions and a readiness check; metrics are intentionally withheld until experts verify the expected sources/citations.

## 6. Implemented features in the current repository

“Implemented” here means code or an operational artifact exists in the current workspace. It does not mean production readiness or verified answer quality.

### Frontend

- Public landing page and About page describe the product, scope and limitations.
- Dashboard overview with topic entry points and suggested questions.
- Chat screen with message composer, English/Hindi and India/international/automatic selectors, suggested prompts, loading/error states, conversation reset, and answer copy action.
- Citation cards show document name, provision, pages, excerpt, authority, version date, review status and source link when present.
- Evidence status, abstention state and the mandatory disclaimer are shown with responses.
- Formulation guide captures the listed product details and displays the service result.
- Conversation history page loads saved conversations and links back to chat.
- Settings page displays service/database health and explains that language/jurisdiction are selected in chat.
- Current chat ID is also saved in browser session storage for restoration in that session.

### Backend/API

The API router includes health/model status, chat, conversation history/read/delete, formulation classification, document list/detail, and feedback submission endpoints. Chat records conversation turns; feedback records a rating/comment optionally tied to a message. CORS and versioned API routing are configured.

### RAG and processing

- PDF scanning, hashing, validation, selectable text extraction, page OCR, metadata validation, duplicate detection, language detection and ingestion pipeline.
- Text normalization, legal-section parsing, chunking/validation, version metadata utilities and oversized legacy chunk repair script.
- Multilingual embeddings and cache/provider abstraction.
- Hybrid full-text/vector retrieval, query processing/classification, jurisdiction filters, reranking component, evidence validation, citation construction/marker validation, abstention and prompt/provider modules.
- IPR, ABS, traditional knowledge, and formulation domain helper modules exist. Some are light prompt/scope helpers rather than deeply specialized, independently evaluated engines.
- Groq default and optional Gemini LLM provider modules.
- Evaluation dataset loader, retrieval/citation/answer/abstention metric primitives and a readiness gate.

### Data and documentation

- A corpus of 47 PDFs is present in `data/raw/`; inventory, metadata and heuristic feature mappings are maintained under `data/metadata/`.
- Audit outputs cover file status, duplicates, overlap, gaps and filename-based feature coverage.
- Architecture, API, corpus, setup, workflow and evaluation documentation exists under `docs/`.

## 7. Current corpus and index state

The latest corpus notes in the repository report:

- **47** raw PDF files. Initial selectable-text audit extracted text from 44; 31 had no low-text pages, 13 had at least one low-text page, and 3 had no selectable text before OCR.
- **42 documents and 7,881 chunks** in the local PostgreSQL/pgvector index, according to the corpus status and gap report dated 30 November 2026. This is a documented local-state claim, not a live database check during preparation of this brief.
- **Five documents indexed partially**, with unreadable pages recorded in metadata: `Biological Diversity Act, 2002. part2 section2.pdf`; `Hague_Agreement_Industrial_Designs.pdf`; `Madrid_Protocol_and_Regulations_2025.pdf`; `Order dated 25-07-2025 enclosing Ayurveda Aahara.pdf`; and `THE AYURVEDIC FORMULARY part 2 1st english edition.pdf`.
- **Four exact duplicate files** remain quarantined across two duplicate groups. The Geographical Indications-named pair is especially suspicious because filenames imply different instruments despite identical bytes; verify against original official documents.
- A malformed WIPO treaty-named PDF is retained but excluded from indexing.
- The project owner’s source/content signoff is documented for 41 indexed records; the WIPO educational publication has a separate verification record. This signoff does not prove current legal version status or claim-to-citation accuracy.

## 8. Not implemented, incomplete, or not yet demonstrated

### Product experience gaps

- No sign-in, user identity, account separation, or access control is visible in the current implementation. Conversation history is exposed by ID and should not be treated as private multi-user storage.
- No source inventory screen is linked in the dashboard, even though document list/detail API endpoints exist.
- No UI for submitting feedback, even though `POST /feedback` exists.
- The UI does not expose conversation deletion, although the API supports it.
- Settings are informational; user preferences are not persisted. Language and jurisdiction are chosen per chat session/request.
- No admin/reviewer workflow for approving source metadata, correcting extracted text, marking versions current, or managing the corpus is present in the visible UI.
- Citations expose metadata and excerpts, but the app does not provide an integrated PDF viewer or highlighted passage navigation.
- No formal browser/mobile accessibility review or production design QA result is recorded.

### Knowledge and legal readiness gaps

- The corpus still has five partially unreadable sources; those pages cannot support evidence-based answers.
- Three FSSAI source PDFs remain missing per the gap report: the 1 September 2025 KoB order, the 19 June 2026 Ayurveda Aahara recipe update (Part 2), and the official English Ayurveda Aahara Regulations 2022 Gazette. Attempts to fetch them reportedly returned HTTP 502.
- The local Patents Act PDF is an older consolidation and does not include the Jan Vishwas (Amendment of Provisions) Act, 2026. Current post-2026 patent-law questions therefore have a known source-currentness gap.
- Duplicate identities and some document mappings still need content-level review. Filename-based mappings are explicitly not evidence of feature coverage.
- Authority, jurisdiction and version date metadata can be blank. A source marked `VERIFIED` records the documented source/content signoff; it is not a guarantee that it is the latest legal text.
- No demonstrated full amendment-history/current-law verification workflow or official translation validation is recorded. Hindi OCR/retrieval and cross-language citation quality need evaluation; AI translations must not be represented as official legal translations.
- The project must not claim restricted TKDL access, binding legal conclusions, or treaty ratification/entry into force without verified evidence.

### Technical and quality gaps

- No evaluation score is currently established. The 40-question evaluation file remains draft/unverified; the runner intentionally stops before producing metrics until citations are manually verified.
- No end-to-end run or live database health check was performed while preparing this brief. The setup guide mentions earlier host limitations (Docker engine/network/dependency availability); treat that note as historical until the current machine is checked.
- Retrieval thresholds, ranking, chunk sizes, Hindi search, reranking, and query classification are starting heuristics rather than tuned, measured settings. The classifier is keyword-based, not a legal issue classifier.
- PostgreSQL full-text search uses the `simple` configuration; Hindi lexical search quality is explicitly unmeasured.
- There is no established production load, latency, reliability, security, privacy, or deployment validation. The architecture is synchronous and has not been measured under load.
- No authenticated rate limiting, abuse controls, or deployment/operations runbook for a public production service is documented.
- Automated tests exist in the repository, but this brief does not claim they pass; no tests were run for this status summary.

## 9. How to run locally

The repository documents Windows 10/11, Python 3.11+, Node.js 20.9+, npm, Docker Desktop and network access as requirements. Tesseract 5 with `eng` and `hin` models is needed for OCR; a valid Groq key is needed for live Groq generation.

At a high level:

1. Copy the root `.env.example` to `.env` if needed and run `docker compose up -d postgres` from the repository root.
2. In `backend/`, create/activate a Python virtual environment, install `requirements.txt`, configure `backend/.env` from its example, set `GROQ_API_KEY`, apply migrations with `alembic upgrade head`, then run `uvicorn app.main:app --reload`.
3. In `frontend/`, configure `.env.local` from its example, run `npm install`, then `npm run dev`.
4. Open the frontend at `http://localhost:3000`; FastAPI docs are at `http://localhost:8000/docs`.
5. From `backend/`, use `python -m scripts.audit_corpus`, `python -m scripts.build_corpus_reports`, `python -m scripts.check_database`, and `python -m scripts.ingest_documents` as appropriate.

See [README.md](README.md) and [docs/development/setup.md](docs/development/setup.md) for exact commands and configuration. Do not commit API keys or database credentials.

## 10. Repository state and interpretation notes

At the time this brief was prepared, `git status` showed many modified tracked files and several untracked files across backend, frontend, corpus metadata, and documentation. Those changes are part of the current workspace snapshot and were left untouched. This brief summarizes the resulting working tree, not just the last commit. It does not attribute those edits to a particular person or claim they are committed.

Some documentation describes architecture or intended operation rather than a verified runtime fact. For example, the index count is taken from the latest corpus report; it was not queried live. A source list is not a promise of answer coverage. A citation is a pointer for human inspection, not an independent legal validation.

## 11. Useful project references

- [README and local setup](README.md)
- [Project context and engineering constraints](PROJECT_CONTEXT.md)
- [System architecture](docs/architecture/system_architecture.md)
- [RAG architecture and limitations](docs/architecture/rag_architecture.md)
- [API contracts](docs/api/api_contracts.md)
- [Corpus status](docs/corpus/corpus_status.md)
- [Source and coverage gaps](data/processed/audit/corpus_gaps.md)
- [Document source inventory notes](docs/corpus/document_sources.md)
- [Development workflow](docs/development/development_workflow.md)
- [Evaluation methodology](docs/evaluation/evaluation_methodology.md)

