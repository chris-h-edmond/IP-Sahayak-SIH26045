# RAG Pipeline Checkpoint

**Audit date:** 2 December 2026  
**Scope:** Raw PDF inventory → ingestion/OCR → chunking/embeddings → PostgreSQL/pgvector → retrieval/ranking → evidence checks → generation/citations → chat API.

## Executive finding

The local index is present and searchable. This audit retrieved the WIPO definition for “what’s an IP”, the Indian Patents Act Section 3 text, and relevant Trade Marks Act and biodiversity passages. The WIPO sentence also passed through the local extractive citation fallback and produced a valid `[C1]` citation.

The old UI examples therefore do not match the current local index state. They showed unverified or irrelevant citations, while the database inspected here reports every indexed document as verified and current retrieval returns different passages. The likely issue is a stale/different running API or database, combined with incomplete metadata and an unconfigured generation provider. I could not confirm which backend process the browser was using, so the UI/database mismatch remains to be checked at runtime.

## What was confirmed

- The configured database is the local PostgreSQL instance on port `5433`, database `ipsakti`.
- Index counts: **42 documents, 7,881 chunks, 7,881 embeddings**.
- Database review status: **42 VERIFIED**.
- Jurisdiction status: **41 UNKNOWN, 1 INTERNATIONAL**.
- Five indexed documents are marked as partially extracted and have unreadable page numbers recorded in metadata.
- Raw folder: 47 PDFs. Existing corpus audit says four duplicate PDFs are quarantined and one malformed WIPO treaty PDF is excluded.
- Embeddings use `intfloat/multilingual-e5-base`, 768 dimensions.
- The index connection and counts were read directly from PostgreSQL. Retrieval checks ran against that same local database.

### Retrieval probes against the current index

| Question | Current local result | Assessment |
| --- | --- | --- |
| “whats an IP” | WIPO 2020, page 1, cosine similarity 0.872. The local fallback selected the exact “creations of the mind” sentence and attached `[C1]`. | Retrieval and citation fallback work for this example. |
| “What does Section 3 of the Patents Act say cannot be patented?” | Patents Act, pages 9–10; the first two results contain the Section 3 heading and continuation text. | Direct statutory retrieval works for this example. |
| “What grounds can prevent a trademark from being registered?” | Trade Marks Act, including a Section 11 relative-grounds chunk on pages 14–15 and a Section 12 chunk on page 15. Other candidates include commentary and less relevant sections. | Relevant text is present, but candidate quality and ordering need evaluation. |
| “When is approval required to access biological resources for commercial use?” | Biological Diversity Act and Rules chunks appear, along with guidelines. | Relevant sources are retrieved, but the top passages mix approval/intimation and procedural guidance. |

The above checks verify retrieval only; they do not establish that generated legal answers are complete or current.

## Pipeline map and failure locations

1. **Chat API** — `POST /api/v1/chat` calls `ChatService.chat`, then `RAGService.answer`. The frontend defaults to `http://localhost:8000/api/v1` in `frontend/src/services/api.ts`.
2. **Query processing** — `query_processor.py` identifies topic, language, jurisdiction and broad in-scope terms. It uses keyword rules, not a general legal issue classifier.
3. **Retrieval** — `hybrid.py` runs semantic and PostgreSQL full-text search, fuses rankings with RRF, then prepends special-case statutory matches. Semantic search uses pgvector cosine distance; keyword search uses PostgreSQL `simple` text search.
4. **Evidence checks** — `evidence_validator.py` checks whether documents are marked verified/conflicting and whether chunks contain text. It does not establish that a passage answers the question, or that its jurisdiction/version matches the requested law.
5. **Answer and citations** — `rag_service.py` sends selected excerpts to the configured provider. If generation fails or emits invalid citation IDs, it tries an extractive fallback. Citations are built from the first 700 characters of each chunk.

## Findings, ordered by impact

### P1 — Current local generation provider is unconfigured

The effective local settings report `llm_provider=groq`, `groq_configured=false`, and `gemini_configured=false`. `Settings.llm_provider` defaults to Groq in `backend/app/core/config.py`; `get_llm_provider()` selects only that configured provider. The Groq constructor raises when the Groq key is absent. The RAG service catches that error and uses the extractive fallback.

The fallback works for the WIPO definition in the local check. It is not a general replacement for generation: it only selects sentences from retrieved excerpts and can abstain if the excerpt does not expose a relevant sentence. The UI’s “generated answer did not contain a citation marker” state is consistent with an older code/runtime path or a different API/index, because the current local WIPO excerpt does produce a safe cited fallback.

**Where:** `backend/app/core/config.py`, `backend/app/rag/generation/llm_provider.py`, `backend/app/rag/generation/groq.py`, `backend/app/rag/rag_service.py`.

### P1 — Missing jurisdiction metadata is masking legal-source scope

Metadata rows for core statutes such as the Trade Marks Act, Patents Act and Biological Diversity Act have blank `jurisdiction`, `authority`, `document_type` and `language` values. Ingestion writes missing jurisdiction as `UNKNOWN` and copies that value to every chunk. This matches the database snapshot: 41 of 42 indexed documents are `UNKNOWN`.

For an India or international query, the normal filter explicitly allows `UNKNOWN` documents. The evidence validator accepts `VERIFIED` documents without checking jurisdiction. Consequently, a source can be officially verified yet still be the wrong jurisdiction for the answer. The owner’s official-source signoff should remain intact; the gap is descriptive metadata, not a reason to re-review document authenticity.

**Where:** `data/metadata/metadata.csv`; `backend/scripts/ingest_documents.py` around the document field assignment; `backend/app/rag/retrieval/filters.py`; `backend/app/rag/retrieval/evidence_validator.py`.

**Indexing trap:** the ingestion script skips a document when its SHA-256 already exists. Editing only the metadata CSV and rerunning normal ingestion will not refresh existing document metadata. Use a metadata reconciliation/update path or a controlled reindex after backing up the database.

### P1 — Exact-match retrieval shortcuts bypass the regular jurisdiction filter

`_explicit_provision_matches`, `_registration_ground_matches`, `_patentability_matches` and `_biodiversity_approval_matches` query chunks directly and do not apply `apply_jurisdiction_filter`. Their results are placed ahead of the fused search list and receive a synthetic score of `1.0`. An explicitly requested jurisdiction can therefore be bypassed by one of these direct paths. The synthetic value also makes these rows look like top-confidence matches even though it is only a priority marker, not a model similarity score.

**Where:** `backend/app/rag/retrieval/hybrid.py`, especially the direct lookups around lines 44–156 and prepend logic around lines 170–181.

### P2 — Full-text search is brittle for natural questions

`keyword_search.py` uses `plainto_tsquery('simple', query)`. This treats the query’s meaningful words as an AND-style search, so natural questions with extra wording often produce no keyword candidates. Semantic retrieval currently carries most questions. The `simple` configuration also has no stemming and needs separate evaluation for Hindi.

**Where:** `backend/app/rag/retrieval/keyword.py`, lines 9–16.

### P2 — Retrieval has no learned or passage-level reranker

RRF combines ranks, but does not judge whether the passage actually answers the question. A small number of hard-coded query expansions and direct SQL matches cover patents, trademark refusal and biodiversity approval. They cannot generalize to every subject in the corpus. The trademark probe retrieved the relevant Section 11 chunk, but also included commentary and a Section 12 passage, showing why the candidate list needs query-aware reranking and evaluation.

**Where:** `backend/app/rag/retrieval/hybrid.py`, `backend/app/rag/retrieval/reranker.py`.

### P2 — Citation excerpts are not selected around the matching evidence

`build_citations()` always returns `chunk.text[:700]`. If the answer-bearing sentence is later in a chunk, the model and extractive fallback may never see it; if the chunk begins with OCR noise or commentary, the citation preview is misleading. The WIPO example happens to place the definition within the first 700 characters.

**Where:** `backend/app/rag/generation/citation_builder.py`; fallback logic in `backend/app/rag/rag_service.py`.

### P2 — Partial OCR is recorded but not surfaced as an answer limitation

Ingestion records `partial_extraction` and unreadable page numbers, but evidence validation and citations do not expose those flags. A relevant question about a missing page could be answered from the remaining text without indicating that part of the document could not be read.

**Where:** `backend/scripts/ingest_documents.py` around lines 74–126; `backend/app/rag/retrieval/evidence_validator.py`; `backend/app/rag/generation/citation_builder.py`.

### P2 — The screenshots and inspected local runtime do not line up

The screenshots show unverified sources and, in the trademark example, sources such as Section 28/Section 12. The current database marks all 42 documents verified, and the current retrieval probe instead returned a Section 11 chunk for the trademark question and Section 3 chunks for the patent question. This is evidence of different runtime state, not proof of exactly which process is stale.

**Where to compare:** frontend API base URL, the running API’s `/api/v1/models/status`, and a fresh `POST /api/v1/chat` request. Do not judge from a previously stored conversation response; create a fresh question after confirming the server is connected to the inspected database.

## Corpus and evaluation limits

- Five documents remain partially OCR-extracted; their unreadable page lists are in the indexed metadata and `docs/corpus/corpus_status.md`.
- The local Patents Act copy is historical and does not establish the current post-2026 consolidated law. Official-source authenticity does not establish legal currency.
- Corpus audit notes additional source gaps and duplicate/malformed files in `data/processed/audit/corpus_gaps.md`.
- The evaluation question set is draft-only and has no expert-reviewed gold citations. There are no credible recall, precision, answer-faithfulness or abstention metrics yet. A handful of successful examples cannot guarantee answers for every possible question.

## Recommended repair sequence

1. **Align the running app to the inspected index.** Check `/api/v1/health` and `/api/v1/models/status`; confirm the backend uses local port 5433/database `ipsakti` and restart the intended backend after config or index changes. Send one fresh chat request and compare its returned citation IDs, document names, pages and evidence status with the local retrieval output.
2. **Configure one answer provider explicitly.** The current local provider has no usable key. Configure the intended provider and model in the runtime environment. Before enabling a hosted provider, decide whether sending retrieved corpus excerpts to that external service is authorized; this audit made no external generation call.
3. **Fill and synchronize metadata.** Populate jurisdiction, authority, document type, language and applicable version dates for each indexed legal source. Keep source review signoff separate from metadata completeness. Add a metadata-only sync or controlled rebuild; a normal ingest run skips unchanged file hashes.
4. **Make jurisdiction a retrieval and evidence invariant.** Apply the same jurisdiction constraint to all direct SQL shortcuts. Unknown jurisdiction should not silently count as jurisdiction-matched legal evidence; ask for clarification or label the source scope as unknown.
5. **Improve candidate quality.** Replace the single all-terms lexical query with tested phrase/term variants, add passage reranking, and select candidates based on relevance and authority. Remove the fake `1.0` score or represent exact-match priority separately from semantic similarity.
6. **Make excerpts evidence-centered.** Build citation/model excerpts around the matching sentence or provision, retain enough neighboring context, and expose partial OCR/version flags in the answer and UI.
7. **Build a reviewed evaluation set.** Cover every domain, jurisdiction, language, question form and abstention case. Record expected source IDs/pages and track Recall@k, MRR, citation validity, faithfulness and abstention before claiming broad readiness.

## Verification record and limits

- Confirmed: local DB connection and index counts; document/jurisdiction status counts; direct retrieval output for the sample questions; exact local WIPO excerpt fallback; runtime model settings.
- No live hosted answer-generation request was made. Automatic review has rejected sending retrieved corpus text to an external model without explicit authorization.
- No source PDFs were modified and no index rebuild was run during this audit.
- No code was changed; this checkpoint is the requested deliverable.
