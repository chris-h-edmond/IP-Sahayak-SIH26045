# RAG architecture

## Pipeline

1. `ingestion.scanner` recursively finds PDFs and hashes bytes. `pdf_validator` uses PyMuPDF to detect unreadable/encrypted files; `pdf_extractor` records per-page text and OCR need. OCRmyPDF is invoked only on a separate destination copy.
2. Source metadata is read from `data/metadata/metadata.csv`. Missing facts remain null/unknown. `metadata_validator` reports required fields.
3. Text is Unicode-normalized, split around recognizable legal provision headings, and chunked at paragraph/sentence/word boundaries. Ingestion uses the embedding tokenizer to stay below the model's 512-token limit (480 tokens maximum including the `passage:` prefix), targeting about 350 tokens with an 80-token carryover. Low-text pages are OCRed via OCRmyPDF to a derived copy when available. Legal-structure preservation still needs corpus-specific QA.
4. `MultilingualE5Provider` loads [`intfloat/multilingual-e5-base`](https://huggingface.co/intfloat/multilingual-e5-base), applies `passage:` and `query:` prefixes and checks configured dimension 768. The model card identifies 768 dimensions and MIT licensing; the model is not evaluated on this corpus yet. Embeddings are normalized and stored with the model ID.
5. Retrieval combines PostgreSQL full-text candidates and pgvector cosine-distance candidates through Reciprocal Rank Fusion. Jurisdiction filters apply before ranking; context size and threshold are configurable.
6. The evidence validator rejects empty or unreviewed sources. Gemini receives only the question and selected excerpts, with untrusted-context instructions.
7. Citation records are built from chunk and document rows. The generator may use only `[C1]` markers for those sources; missing markers cause abstention. Citation status remains `UNVERIFIED` until manual claim-level verification exists.

## Honest limits

- Search ranking, similarity cutoff and chunk lengths are starting points, not evaluated parameters.
- A single query classifier uses keyword rules; it is not a legal issue classifier.
- The current FTS query uses PostgreSQL's `simple` configuration. Hindi lexical search and reranking need evaluation.
- Retrieval across a large corpus may need HNSW/IVFFlat indexing; no index should be built until actual corpus size and queries justify it.
- Current ingest code records per-file failures and does not overwrite originals; manually reviewed metadata and extraction QA are prerequisites.
