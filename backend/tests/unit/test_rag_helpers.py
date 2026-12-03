import unittest
from unittest.mock import Mock, patch
from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from app.rag.domains.formulation import FormulationFacts, missing_information
from app.rag.evaluation.retrieval_metrics import mean_reciprocal_rank, precision_at_k, recall_at_k
from app.rag.generation.citation_validator import validate_citation_markers
from app.rag.ingestion.duplicate_detector import exact_duplicate_groups
from app.rag.ingestion.metadata_validator import resolve_review_status
from app.rag.ingestion.scanner import ScannedFile
from app.rag.processing.chunker import chunk_pages
from app.rag.processing.section_parser import split_provisions
from app.rag.retrieval.query_processor import detect_jurisdiction, detect_query_language, detect_topic, is_in_scope
from app.rag.retrieval.hybrid import hybrid_search
from app.rag.retrieval.hybrid import _focused_queries
from app.rag.retrieval.filters import apply_jurisdiction_filter
from app.db.models import Document


class RagHelperTests(unittest.TestCase):
    def test_section_parser_keeps_provision_with_text(self):
        pieces = split_provisions("Intro\n\nSection 3(p)\nTraditional knowledge\n\nRule 8\nFiling")
        self.assertEqual([piece[0] for piece in pieces], [None, "Section 3(p)", "Rule 8"])
        self.assertIn("Traditional knowledge", pieces[1][1])

    def test_chunker_preserves_page_and_provision(self):
        chunks = chunk_pages([(1, "Section 4\n" + ("Important legal text. " * 25)), (2, "Continuation text." * 5)], target_tokens=24, max_tokens=36, overlap_tokens=8)
        self.assertTrue(chunks)
        self.assertTrue(all(c.provision == "Section 4" for c in chunks))
        self.assertTrue(all(c.page_start is not None and c.page_end is not None for c in chunks))
        self.assertTrue(all(c.token_count <= 36 for c in chunks))

    def test_chunker_uses_supplied_tokenizer_limit(self):
        counter = lambda text: len(text.split())
        chunks = chunk_pages([(1, "Section 5\n" + ("one two three four five six seven eight. " * 25))], target_tokens=28, max_tokens=40, overlap_tokens=6, token_counter=counter)
        self.assertTrue(chunks)
        self.assertTrue(all(counter("passage: " + chunk.text) <= 40 for chunk in chunks))

    def test_chunker_splits_oversized_unbroken_ocr_runs(self):
        counter = len
        chunks = chunk_pages([(1, "X" * 1200)], target_tokens=80, max_tokens=100, overlap_tokens=10, token_counter=counter)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(counter("passage: " + chunk.text) <= 100 for chunk in chunks))

    def test_duplicate_detector_groups_hashes(self):
        one = ScannedFile(path=__import__("pathlib").Path("a.pdf"), sha256="same", valid_pdf_signature=True, size_bytes=1)
        two = ScannedFile(path=__import__("pathlib").Path("b.pdf"), sha256="same", valid_pdf_signature=True, size_bytes=1)
        three = ScannedFile(path=__import__("pathlib").Path("c.pdf"), sha256="different", valid_pdf_signature=True, size_bytes=1)
        self.assertEqual(exact_duplicate_groups([one, two, three]), [[one, two]])

    def test_query_language_and_topic(self):
        self.assertEqual(detect_query_language("क्या पारंपरिक ज्ञान पेटेंट हो सकता है?"), "HINDI")
        self.assertEqual(detect_topic("Can traditional knowledge be patented?"), "TRADITIONAL_KNOWLEDGE")
        self.assertEqual(detect_jurisdiction("Can traditional knowledge be patented in India?"), "INDIA")
        self.assertEqual(detect_jurisdiction("What is the purpose of the PCT?"), "INTERNATIONAL")
        self.assertEqual(detect_jurisdiction("What does Section 3 of the Patents Act say?"), "INDIA")

    def test_focused_retrieval_variants_target_relevant_legal_sections(self):
        self.assertEqual(
            _focused_queries("What does Section 3 of the Patents Act say cannot be patented?"),
            ["Patents Act section 3 inventions not patentable"],
        )
        self.assertIn("section 9 absolute grounds", _focused_queries("What grounds prevent a trademark from being registered?")[0])
        self.assertIn("prior approval", _focused_queries("When is approval required to access biological resources for commercial use?")[0])
        self.assertIn("Patents Act section 3", _focused_queries("What does the Patents Act say is not patentable?")[0])

    def test_owner_confirmed_official_source_signoff_survives_metadata_gaps(self):
        row = {"review_status": "VERIFIED", "review_basis": "USER_CONFIRMED_OFFICIAL_DOWNLOAD"}
        self.assertEqual(resolve_review_status(row, ["authority", "version_date"]), "VERIFIED")
        self.assertEqual(resolve_review_status({"review_status": "VERIFIED"}, ["authority"]), "UNVERIFIED")

    def test_specific_traditional_knowledge_topic_wins_over_patent_keyword(self):
        self.assertEqual(detect_topic("Can traditional knowledge be patented?"), "TRADITIONAL_KNOWLEDGE")

    def test_jurisdiction_filter_keeps_unknown_documents_as_candidates(self):
        statement = apply_jurisdiction_filter(select(Document), "INDIA")
        compiled = statement.compile(dialect=postgresql.dialect())
        self.assertIn(" OR ", str(compiled))
        self.assertIn("INDIA", compiled.params.values())
        self.assertIn("UNKNOWN", compiled.params.values())

    def test_hyphenated_benefit_sharing_is_in_scope(self):
        query = "What benefit-sharing rules apply to a medicinal plant?"
        self.assertEqual(detect_topic(query), "ABS")
        self.assertTrue(is_in_scope(query))

    def test_empty_index_abstains_without_loading_embeddings(self):
        db = Mock()
        db.scalar.return_value = None
        with patch("app.rag.retrieval.hybrid.semantic_search") as semantic:
            self.assertEqual(hybrid_search(db, "patent traditional knowledge", "INDIA"), [])
        semantic.assert_not_called()

    def test_citation_marker_must_reference_retrieved_citation(self):
        citations = [{"citation_id": "C1"}]
        self.assertTrue(validate_citation_markers("Supported by [C1].", citations))
        self.assertFalse(validate_citation_markers("Supported by [C2].", citations))
        self.assertFalse(validate_citation_markers("No source marker.", citations))

    def test_formulation_missing_fields_are_explicit(self):
        facts = FormulationFacts("Name", ["A"], [], [], "powder", "use", None, None, None)
        self.assertIn("ingredients and proportions", missing_information(facts))
        self.assertIn("botanical names", missing_information(facts))

    def test_retrieval_metrics(self):
        relevant = {"right"}
        ranked = ["wrong", "right", "other"]
        self.assertAlmostEqual(precision_at_k(relevant, ranked, 2), 0.5)
        self.assertEqual(recall_at_k(relevant, ranked, 2), 1.0)
        self.assertEqual(mean_reciprocal_rank(relevant, ranked), 0.5)


if __name__ == "__main__":
    unittest.main()
