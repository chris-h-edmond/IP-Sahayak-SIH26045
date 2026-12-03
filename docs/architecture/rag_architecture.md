# RAG architecture

## Pipeline

1. `ingestion.scanner` recursively finds PDFs and hashes bytes. `pdf_validator` uses PyMuPDF to detect unreadable/encrypted files; `pdf_extractor` records per-page text and OCR need, then runs PyMuPDF/Tesseract OCR only on low-text pages. Original PDFs are never modified. OCR languages are selected by source filename; English and Hindi models are kept under the ignored local `.cache/tesseract/tessdata` directory.
2. Source metadata is read from `data/metadata/metadata.csv`. Missing facts remain null/unknown. `metadata_validator` reports required fields.
3. Text is Unicode-normalized, split around recognizable legal provision headings, and chunked at paragraph/sentence/word boundaries. Ingestion uses the embedding tokenizer with a 480-token chunk maximum, targets about 350 tokens, and carries an 80-token overlap where it fits. Oversized unbroken OCR runs are split; overlap is dropped if it would exceed the chunk maximum. Documents with some unresolved pages are indexed as `INDEXED_PARTIAL`; page numbers are saved in document metadata, and `--retry-partial` retries those sources later.
4. `MultilingualE5Provider` loads [`intfloat/multilingual-e5-base`](https://huggingface.co/intfloat/multilingual-e5-base), applies `passage:` and `query:` prefixes and checks configured dimension 768. It validates full input length before encoding so text cannot be silently truncated at the model's 512-token limit. Embeddings are normalized and stored with the model ID.
5. Retrieval combines PostgreSQL full-text candidates and pgvector cosine-distance candidates through Reciprocal Rank Fusion. Natural-language boilerplate is kept out of the search query; narrow legal-language variants are added for explicit sections, trademark refusal grounds, and biodiversity approval questions. Explicit Act/section references get a direct provision lookup before fusion. Jurisdiction filters apply before ranking; `UNKNOWN`-jurisdiction chunks remain candidates so missing metadata does not hide matching text, while the evidence validator still prevents unverified sources from supporting an answer. Context size and threshold are configurable.
6. The evidence validator rejects empty or unreviewed sources. The configured LLM provider receives only the question and selected excerpts, with untrusted-context instructions. Groq is the default provider.
7. Citation records are built from chunk and document rows. The prompt requires exact `[C1]` markers and the validator rejects unknown IDs. If generation omits markers, the service falls back to a query-matched sentence quoted from a retrieved passage with a server-authored citation; it abstains only when no safe source sentence can be selected. Citation status follows the source review status.

## Honest limits

- Search ranking, similarity cutoff and chunk lengths are starting points, not evaluated parameters.
- A single query classifier uses keyword rules; it is not a legal issue classifier.
- The current FTS query uses PostgreSQL's `simple` configuration. Hindi lexical search and reranking need evaluation.
- Retrieval across a large corpus may need HNSW/IVFFlat indexing; no index should be built until actual corpus size and queries justify it.
- `scripts/repair_oversized_chunks.py` can find and re-embed legacy over-limit chunks; run without `--apply` to preview and with it to repair.
- Current ingest code records per-file failures and does not overwrite originals; manually reviewed metadata and extraction QA are prerequisites.
