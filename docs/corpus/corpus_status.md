# Corpus status

Last reviewed: 29 November 2026. Raw documents are retained in root `data/raw/`.

- 46 PDF-named files are inventoried.
- Prior Poppler audit: 45 opened and yielded page counts; `WIPO_Treaty_Genetic_Resources_Traditional_Knowledge_2024.pdf` failed parsing and needs replacement/inspection.
- SHA-256 reports two exact duplicate pairs; no originals have been deleted or merged.
- PyMuPDF was unavailable in the previous audit because package download was blocked. Text extraction, Hindi readability, OCR need, and overlap analysis are pending.
- Metadata rows are blank/unverified; legal versions and effective dates must not be inferred from names.
- Feature mappings are filename-based candidates, not content-reviewed coverage.
- FSSAI official English 2022 regulations, 1 September 2025 KoB order, and 19 June 2026 Part 2 recipe update were not found among local filenames when checked; see the audit gap note for official URLs.
- The 40-question evaluation CSV is draft-only, with citations unverified. Do not use it as gold data or report metrics until expert review is complete.

Next steps: repair the invalid PDF source; install PyMuPDF and OCR tooling; run extraction and inspect Hindi pages; verify duplicate pairs and every source's version; acquire missing official documents; complete metadata and feature mapping; then ingest into a fresh pgvector database.
