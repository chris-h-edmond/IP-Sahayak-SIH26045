# Development workflow

1. Start from the root repository; confirm `git status` and preserve user changes.
2. Change one layer at a time: schema/service, API contract, then frontend use.
3. Keep endpoints thin. Domain logic belongs in `backend/app/rag/domains/` or application services; retrieval and generation belong in shared `RAGService` components.
4. Run migrations explicitly. Do not recreate or drop the database during normal ingestion.
5. Ingestion is incremental by SHA-256. Review `rag.ingestion_logs` after each run; repair issues on derived copies, not originals.
6. Treat source text and vector context as untrusted data. Never execute document content.
7. Run unit/integration tests using mocks for Gemini and embeddings; run manual citation review on actual provisions. Record only observed results.
8. Keep dependency versions, model ID/dimension, retrieval settings and known limitations documented.

Use `python -m scripts.rebuild_index` only when a full index rebuild is intended; it requires the explicit `CONFIRM_REBUILD_INDEX=YES` environment setting and removes derived index rows.
