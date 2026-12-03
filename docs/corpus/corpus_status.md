# Corpus status

Last audited: 30 November 2026. Raw sources are retained in `data/raw/`; generated text and index records are derived artifacts.

## Audit and index

- 47 PDF files are in `data/raw/`. PyMuPDF extracted selectable text from 44; 31 have no low-text pages, 13 have at least one low-text page, and 3 scanned files have no selectable text.
- The local PostgreSQL/pgvector index contains 42 documents and 7,881 chunks. The project owner confirmed the other 41 indexed documents were downloaded from official sources and their contents verified; this signoff is recorded as `USER_CONFIRMED_OFFICIAL_DOWNLOAD`. The WIPO educational source retains its independent verification record.
- OCR made the previously skipped low-text documents searchable. Five are indexed as `INDEXED_PARTIAL`; unreadable pages are recorded in each document's `metadata_json`: `Biological Diversity Act, 2002. part2 section2.pdf` (28), `Hague_Agreement_Industrial_Designs.pdf` (4, 6, 40, 92, 111), `Madrid_Protocol_and_Regulations_2025.pdf` (2, 6, 40, 142, 154), `Order dated 25-07-2025 enclosing Ayurveda Aahara.pdf` (58 pages), and `THE AYURVEDIC FORMULARY part 2 1st english edition.pdf` (57, 134).
- Eight other OCR-affected PDFs were indexed with all pages passing the low-text threshold. Four exact-duplicate files remain quarantined across two duplicate groups. The malformed WIPO treaty PDF is excluded.
- `WIPO_What_is_Intellectual_Property_2020.pdf` was added from WIPO’s official publication URL. Metadata records the authority, 2020 publication year, international scope, and educational status.
- The two exact duplicate pairs are the Biological Diversity Regulations pair and the conflictingly named `Geographical Indications Act, 1999.pdf` / `GI_Rules_2002.pdf` pair. Verify the latter against official originals before indexing either copy.
- The malformed `WIPO_Treaty_Genetic_Resources_Traditional_Knowledge_2024.pdf` is retained but excluded. Replace it only with a verified official source.

## Remaining readiness work

- Re-run `python -m scripts.ingest_documents --retry-partial` after OCR/model improvements. Five page groups remain unreadable and cannot support answers until recovered.
- Some authority, jurisdiction, and version-date metadata remains blank where it was not recorded in the source inventory. A `VERIFIED` review status records the project owner's source/content signoff; citation version fields remain blank when no date is present in metadata.
- The local `Patents Act, 1970.pdf` is a historical consolidation and does not include the Jan Vishwas (Amendment of Provisions) Act, 2026. Its official-source authenticity is owner-confirmed, but it cannot establish the current post-2026 legal text. The newer consolidation could not be downloaded from India Code in this environment.
- Review the duplicate identities, acquire the missing sources listed in `data/processed/audit/corpus_gaps.md`, and check the latest per-file ingestion log before treating the index as ready for legal answering.
- The 40-question evaluation CSV remains draft-only. Do not report metrics until it has expert-reviewed citations and answers.
