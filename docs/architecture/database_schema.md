# Database schema

One PostgreSQL database with the pgvector extension. Alembic's initial migration creates the following logical groups:

| Schema | Tables | Use |
| --- | --- | --- |
| `app` | `conversations`, `messages`, `feedback` | Conversation history and user feedback |
| `rag` | `documents`, `document_versions`, `document_chunks`, `embeddings`, `ingestion_logs`, `source_relationships` | Source metadata, reviewed versions, page/provision chunks, vectors, duplicate/amendment links, indexing outcomes |
| `evaluation` | `evaluation_questions`, `evaluation_results` | Gold questions and measured runs |

`rag.embeddings.vector` uses `vector(EMBEDDING_DIMENSION)`. The default is 768, matching the configured multilingual-e5-base model card; changing models requires an explicit migration/reindex strategy. Each chunk stores source document, index, text, page range, provision, language, jurisdiction, feature tags, and model version.

Documents are content-addressed by SHA-256 for incremental ingestion. Conversations and messages use UUIDs and cascade deletes. Store only the data needed for user-visible history and evaluation; no authentication or multi-user ownership model is implemented yet.

Initialize with `alembic upgrade head`; routine ingestion never recreates the database. `scripts.rebuild_index` is intentionally destructive to indexed RAG documents and requires `CONFIRM_REBUILD_INDEX=YES`; it does not alter PDFs.
