"""Regression checks for ranking, scope, budgets, evidence and evaluation arithmetic.

Uses unittest from the standard library and is also discoverable by pytest.
All imported lessons guard main(), so these checks need no Ollama service.
"""

import importlib.util
from pathlib import Path
import sys
import unittest

from langchain_core.documents import Document
from pydantic import ValidationError


ROOT = Path(__file__).resolve().parents[1] / "02-advanced-rag"


def load_lesson(day: str, filename: str):
    name = day.replace("-", "_") + "_" + filename.removesuffix(".py")
    spec = importlib.util.spec_from_file_location(name, ROOT / day / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


rrf = load_lesson("day-05", "02_rrf.py")
filters = load_lesson("day-05", "03_metadata_filtering.py")
multi = load_lesson("day-06", "02_multi_query.py")
compression = load_lesson("day-06", "03_contextual_compression.py")
parents = load_lesson("day-06", "04_parent_child.py")
selection = load_lesson("day-06", "05_context_selection.py")
citations = load_lesson("day-06", "06_citation_generation.py")
grounding = load_lesson("day-06", "07_grounding_validation.py")
evaluation = load_lesson("day-06", "08_retrieval_evaluation.py")


class RetrievalWorkflowTests(unittest.TestCase):
    def test_rrf_aggregates_by_id_and_does_not_mutate_inputs(self):
        first = Document(id="a", page_content="A", metadata={"source": "a.txt"})
        second = Document(id="b", page_content="B")
        ranked = rrf.reciprocal_rank_fusion({"lexical": [second, first, first], "semantic": [first]})
        self.assertEqual([item.id for item in ranked], ["a", "b"])
        self.assertAlmostEqual(ranked[0].metadata["rrf_score"], 1 / 62 + 1 / 61)
        self.assertEqual(first.metadata, {"source": "a.txt"})

    def test_rrf_empty_ties_and_missing_identity(self):
        a, b = Document(id="a", page_content="A"), Document(id="b", page_content="B")
        self.assertEqual(rrf.reciprocal_rank_fusion({"empty": []}), [])
        self.assertEqual([document.id for document in rrf.reciprocal_rank_fusion({"x": [b], "y": [a]})], ["a", "b"])
        with self.assertRaises(ValueError):
            rrf.reciprocal_rank_fusion({"x": [Document(page_content="No ID")]})

    def test_metadata_scope_and_no_eligible_documents(self):
        documents = [Document(id=product, page_content="CSV", metadata={"product": product})
                     for product in ["alpha", "beta"]]
        self.assertEqual([document.id for document in filters.eligible_documents(documents, "alpha")], ["alpha"])
        self.assertEqual(filters.eligible_documents(documents, "missing"), [])

    def test_multi_query_union_uses_identity(self):
        a, b = Document(id="a", page_content="Same text"), Document(id="b", page_content="Same text")
        self.assertEqual([document.id for document in multi.unique_documents([[a], [a, b]])], ["a", "b"])

    def test_compression_preserves_provenance_and_does_not_mutate(self):
        document = Document(id="a", page_content="Download CSV reports. Reset passwords by email.",
                            metadata={"source": "manual.txt"})
        result = compression.compress({"question": "CSV download", "documents": [document]})
        self.assertEqual(result[0].page_content, "Download CSV reports.")
        self.assertEqual(result[0].metadata["source"], "manual.txt")
        self.assertIn("Reset passwords", document.page_content)
        self.assertEqual(compression.compress({"question": "aardvark", "documents": [document]}), [])

    def test_parent_deduplication_and_missing_parent(self):
        parent = Document(id="p", page_content="Parent")
        hits = [Document(id=str(index), page_content="Child", metadata={"parent_id": "p"}) for index in range(2)]
        self.assertEqual(parents.resolve_parents(hits, {"p": parent}), [parent])
        with self.assertRaises(KeyError):
            parents.resolve_parents(hits, {})

    def test_context_budget_includes_headers_and_skips_oversized_passages(self):
        large = Document(id="big", page_content="x" * 500, metadata={"source": "big.txt"})
        small = Document(id="small", page_content="Short.", metadata={"source": "small.txt"})
        duplicate_source = Document(id="copy", page_content="Other.", metadata={"source": "small.txt"})
        exact_budget = len(selection.block(small))
        result = selection.select_context({"documents": [large, small, duplicate_source], "max_chars": exact_budget})
        self.assertEqual([document.id for document in result["documents"]], ["small"])
        self.assertEqual(result["used_chars"], exact_budget)
        self.assertEqual(selection.select_context({"documents": [small], "max_chars": 0})["context"], "")
        with self.assertRaises(ValueError):
            selection.select_context({"documents": [], "max_chars": -1})

    def test_citation_renderer_rejects_fabricated_or_unretrieved_evidence(self):
        text = "Download CSV reports."
        document = Document(id="exports", page_content=text, metadata={"source": "exports.txt"})
        valid = citations.CitedAnswer(citations=[citations.Citation(source_id="exports", quote=text)])
        self.assertIn("[exports]", citations.render_verified(valid, [document]))
        self.assertIn("citation check failed", citations.render_verified(valid, []))
        bad = citations.CitedAnswer(citations=[citations.Citation(source_id="exports", quote="Reports never expire.")])
        self.assertIn("citation check failed", citations.render_verified(bad, [document]))
        self.assertIn("do not know", citations.render_verified(citations.CitedAnswer(citations=[]), [document]))
        with self.assertRaises(ValidationError):
            citations.Citation(source_id="[exports]", quote=text)

    def test_grounding_checks_claim_in_addition_to_real_source_quote(self):
        evidence = "Reports expire after seven days."
        documents = [Document(id="retention", page_content=evidence)]
        for text, source, quote in [("Reports never expire.", "retention", evidence),
                                    (evidence, "fake", evidence),
                                    ("Reports never expire.", "retention", "Reports never expire.")]:
            claim = grounding.Claim(text=text, source_id=source, quote=quote)
            result = grounding.validate_grounding({"claims": [claim], "documents": documents})
            self.assertFalse(result["accepted"])
            self.assertTrue(result["abstain"])
        claim = grounding.Claim(text=evidence, source_id="retention", quote=evidence)
        self.assertTrue(grounding.validate_grounding({"claims": [claim], "documents": documents})["accepted"])

    def test_retrieval_metric_arithmetic_and_no_answer_labels(self):
        metrics = evaluation.retrieval_metrics(["wrong", "a", "a"], {"a", "b"}, k=2)
        self.assertEqual(metrics["precision"], 0.5)
        self.assertEqual(metrics["recall"], 0.5)
        self.assertEqual(metrics["mrr"], 0.5)
        self.assertEqual(evaluation.retrieval_metrics(["a"], {"a"}, k=2)["precision"], 0.5)
        empty = evaluation.retrieval_metrics([], set())
        self.assertIsNone(empty["recall"])
        self.assertEqual(empty["empty_result"], 1.0)


if __name__ == "__main__":
    unittest.main()
