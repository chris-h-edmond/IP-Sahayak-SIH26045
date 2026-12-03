import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from app.rag.rag_service import RAGService, _contextualize_question


class RagAnswerPipelineTests(unittest.TestCase):
    def setUp(self):
        self.service = RAGService()
        self.db = Mock()
        self.verified_chunk = SimpleNamespace(
            id="wipo-chunk-1",
            text=(
                "Intellectual property (IP) refers to creations of the mind — everything "
                "from works of art to inventions, computer programs to trademarks and "
                "other commercial signs."
            ),
            provision=None,
            page_start=1,
            page_end=1,
        )
        self.verified_doc = SimpleNamespace(
            id="wipo-doc-1",
            title="WIPO What is Intellectual Property 2020",
            authority="World Intellectual Property Organization",
            source_url="https://www.wipo.int/edocs/pubdocs/en/wipo_pub_450_2020.pdf",
            version_date="2020",
            review_status="VERIFIED",
            metadata_json={},
        )
        self.unverified_chunk = SimpleNamespace(
            id="trips-chunk-1",
            text="The TRIPS Agreement covers intellectual property rights.",
            provision="Article 7",
            page_start=6,
            page_end=6,
        )
        self.unverified_doc = SimpleNamespace(
            id="trips-doc-1",
            title="TRIPS Agreement",
            authority=None,
            source_url=None,
            version_date=None,
            review_status="UNVERIFIED",
            metadata_json={},
        )

    @patch("app.rag.rag_service.get_llm_provider")
    @patch("app.rag.rag_service.hybrid_search")
    def test_missing_model_citation_falls_back_to_verified_source_quote(self, search, provider):
        search.return_value = [
            (self.verified_chunk, self.verified_doc, 0.84),
            (self.unverified_chunk, self.unverified_doc, 0.82),
        ]
        provider.return_value.generate.return_value = "IP protects creative and inventive work."

        result = self.service.answer(self.db, "What kinds of creations can IP protect?", "AUTO", "ENGLISH")

        self.assertFalse(result["abstained"])
        self.assertEqual(result["evidence_status"], "PARTIALLY_SUPPORTED")
        self.assertIn("creations of the mind", result["answer"])
        self.assertIn("[C1]", result["answer"])
        self.assertEqual([c["citation_status"] for c in result["citations"]], ["VERIFIED"])
        self.assertIn("were excluded from this response", result["answer"])

    @patch("app.rag.rag_service.get_llm_provider")
    @patch("app.rag.rag_service.hybrid_search")
    def test_model_failure_uses_relevant_verified_source_quote(self, search, provider):
        search.return_value = [(self.verified_chunk, self.verified_doc, 0.84)]
        provider.return_value.generate.side_effect = RuntimeError("provider unavailable")

        result = self.service.answer(self.db, "What kinds of creations can IP protect?", "AUTO", "ENGLISH")

        self.assertFalse(result["abstained"])
        self.assertEqual(result["evidence_status"], "SUPPORTED")
        self.assertIn("creations of the mind", result["answer"])
        self.assertIn("[C1]", result["answer"])

    @patch("app.rag.rag_service.get_llm_provider")
    @patch("app.rag.rag_service.hybrid_search")
    def test_unknown_citation_id_falls_back_to_verified_source_quote(self, search, provider):
        search.return_value = [(self.verified_chunk, self.verified_doc, 0.84)]
        provider.return_value.generate.return_value = "An unsupported statement. [C99]"

        result = self.service.answer(self.db, "What kinds of creations can IP protect?", "AUTO", "ENGLISH")

        self.assertFalse(result["abstained"])
        self.assertIn("creations of the mind", result["answer"])
        self.assertIn("[C1]", result["answer"])
        self.assertNotIn("[C99]", result["answer"])

    @patch("app.rag.rag_service.get_llm_provider")
    @patch("app.rag.rag_service.hybrid_search")
    def test_no_relevant_quoted_sentence_still_abstains(self, search, provider):
        chunk = SimpleNamespace(**{**vars(self.verified_chunk), "text": "A source paragraph about agricultural policy only."})
        search.return_value = [(chunk, self.verified_doc, 0.84)]
        provider.return_value.generate.return_value = "Unsupported claim without a citation."

        result = self.service.answer(self.db, "What kinds of creations can IP protect?", "AUTO", "ENGLISH")

        self.assertTrue(result["abstained"])
        self.assertEqual(result["evidence_status"], "INSUFFICIENT_EVIDENCE")
        self.assertIn("no source sentence", result["answer"])

    @patch("app.rag.rag_service.get_llm_provider")
    @patch("app.rag.rag_service.hybrid_search")
    def test_comparison_fallback_quotes_both_supported_sides(self, search, provider):
        patent_chunk = SimpleNamespace(**{
            **vars(self.verified_chunk),
            "id": "patent-chunk",
            "text": "Patents protect qualifying inventions and processes.",
        })
        copyright_chunk = SimpleNamespace(**{
            **vars(self.verified_chunk),
            "id": "copyright-chunk",
            "text": "Copyright protects original literary and artistic works.",
        })
        search.return_value = [
            (patent_chunk, self.verified_doc, 0.84),
            (copyright_chunk, self.verified_doc, 0.82),
        ]
        provider.return_value.generate.return_value = "Patents and copyright differ."

        result = self.service.answer(self.db, "Compare patents and copyright protection.", "AUTO", "ENGLISH")

        self.assertFalse(result["abstained"])
        self.assertIn("Patents protect qualifying inventions", result["answer"])
        self.assertIn("Copyright protects original", result["answer"])
        self.assertIn("[C1]", result["answer"])
        self.assertIn("[C2]", result["answer"])

    def test_context_only_uses_history_for_follow_up_questions(self):
        history = [{"role": "user", "content": "Can traditional knowledge be patented?"}]
        self.assertEqual(
            _contextualize_question("What about in India?", history),
            "Can traditional knowledge be patented? What about in India?",
        )
        self.assertEqual(
            _contextualize_question("What is copyright?", history),
            "What is copyright?",
        )


if __name__ == "__main__":
    unittest.main()
