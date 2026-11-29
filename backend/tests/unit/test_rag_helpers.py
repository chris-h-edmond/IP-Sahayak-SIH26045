import unittest

from app.rag.domains.formulation import FormulationFacts, missing_information
from app.rag.evaluation.retrieval_metrics import mean_reciprocal_rank, precision_at_k, recall_at_k
from app.rag.generation.citation_validator import validate_citation_markers
from app.rag.ingestion.duplicate_detector import exact_duplicate_groups
from app.rag.ingestion.scanner import ScannedFile
from app.rag.processing.chunker import chunk_pages
from app.rag.processing.section_parser import split_provisions
from app.rag.retrieval.query_processor import detect_jurisdiction, detect_query_language, detect_topic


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

    def test_duplicate_detector_groups_hashes(self):
        one = ScannedFile(path=__import__("pathlib").Path("a.pdf"), sha256="same", valid_pdf_signature=True, size_bytes=1)
        two = ScannedFile(path=__import__("pathlib").Path("b.pdf"), sha256="same", valid_pdf_signature=True, size_bytes=1)
        three = ScannedFile(path=__import__("pathlib").Path("c.pdf"), sha256="different", valid_pdf_signature=True, size_bytes=1)
        self.assertEqual(exact_duplicate_groups([one, two, three]), [[one, two]])

    def test_query_language_and_topic(self):
        self.assertEqual(detect_query_language("क्या पारंपरिक ज्ञान पेटेंट हो सकता है?"), "HINDI")
        self.assertEqual(detect_topic("Can traditional knowledge be patented?"), "PATENTS")
        self.assertEqual(detect_jurisdiction("Can traditional knowledge be patented in India?"), "INDIA")
        self.assertEqual(detect_jurisdiction("What is the purpose of the PCT?"), "INTERNATIONAL")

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
