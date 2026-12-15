"""Offline evaluation uses actual SDK results with transport forbidden."""
from copy import deepcopy
from common import OfflineCase
from support_app.evaluation.offline import run_evaluation, compare, load_examples
from support_app.evaluation.evaluators import score_evidence
from support_app.workflow.runner import run_graph
from support_app.config import Settings

class EvaluatorTests(OfflineCase):
    def test_sdk_baseline_and_candidate_same_contract(self):
        baseline = run_evaluation()
        candidate = run_evaluation(regressed=True)
        self.assertEqual(len(baseline["rows"]), 6)
        self.assertTrue(all(value == 1 for value in baseline["means"].values()))
        self.assertAlmostEqual(candidate["means"]["exact_answer"], 5 / 6)
        self.assertEqual(candidate["means"]["retrieval_recall"], 1)
        self.assertAlmostEqual(compare(baseline, candidate)["exact_answer"], -1 / 6)
        self.assertEqual(baseline["coverage"]["retrieval_recall"], 3)
        self.assertEqual(baseline["coverage"]["exact_answer"], 6)

    def test_comparison_refuses_different_dataset_or_evaluators(self):
        report = run_evaluation()
        for field in ["dataset_sha256", "evaluator_version", "generator", "judge"]:
            other = deepcopy(report)
            other[field] = "changed"
            with self.assertRaisesRegex(ValueError, field):
                compare(report, other)

    def test_incorrect_retrieval_and_citation_score_zero(self):
        examples, _ = load_examples()
        beta = next(example for example in examples if example.inputs["product"] == "beta")
        alpha = run_graph({"question": "Export Alpha", "product": "alpha"},
                          settings=Settings(db_path=self.db))
        scores = score_evidence(alpha, beta.outputs, "beta")
        self.assertEqual(scores["retrieval_recall"], 0)
        self.assertEqual(scores["citation_accuracy"], 0)
        self.assertEqual(scores["extractive_groundedness"], 0)
        self.assertEqual(scores["source_set_match"], 0)

    def test_no_evidence_recall_is_not_perfect_score(self):
        examples, _ = load_examples()
        price = next(example for example in examples if example.metadata["case_id"] == "unsupported-price")
        output = run_graph(price.inputs, settings=Settings(db_path=self.db))
        scores = score_evidence(output, price.outputs, "alpha")
        self.assertIsNone(scores["retrieval_recall"])
        self.assertIsNone(scores["citation_accuracy"])
        self.assertEqual(scores["extractive_groundedness"], 1)
