# API contracts

Base path: `/api/v1`. Interactive OpenAPI is served at `/docs` in development.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | API and database state |
| GET | `/models/status` | Configured LLM/embedding/OCR capabilities (no secrets returned) |
| POST | `/chat` | RAG answer, conversation persistence, citations and evidence status |
| GET | `/chat/history` | Recent conversations |
| GET | `/chat/{conversation_id}` | Conversation messages |
| DELETE | `/chat/{conversation_id}` | Delete one conversation |
| POST | `/formulation/classify` | Preliminary evidence-aware formulation review |
| GET | `/documents` | Filter/list source inventory |
| GET | `/documents/{document_id}` | Source metadata |
| POST | `/feedback` | Rating and optional feedback |

## Chat

Request: `{ "conversation_id": null, "message": "...", "jurisdiction": "INDIA|INTERNATIONAL|AUTO", "language": "ENGLISH|HINDI|AUTO" }`.

Response includes conversation/message IDs, answer, detected topic/language, `evidence_status`, chunk-derived citations, abstention flag, and disclaimer. Recent turns may be used to resolve follow-up references, but are not evidence. Citations expose document name, provision, page, authority, source URL, version date, review status, chunk ID and excerpt. A citation may still be unverified.

## Formulation

POST `/formulation/classify` accepts name, ingredients, botanical names, proportions, dosage form, intended use, claims, classical reference and manufacturing details. The system lists missing fields and returns `UNCERTAIN_INSUFFICIENT_INFORMATION` until necessary facts and supporting sources exist. It does not issue binding determinations.

Error responses use standard FastAPI `detail`. Database/model outages do not return a fabricated answer.
