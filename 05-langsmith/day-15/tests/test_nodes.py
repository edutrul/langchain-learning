"""Contracts of services and primary workflow nodes."""
from types import SimpleNamespace
from unittest.mock import patch
from common import OfflineCase
import json
from langchain_core.messages import SystemMessage, HumanMessage
from support_app.config import Settings
from support_app.services.generation import Candidate, Citation, generate
from support_app.services.judge import validate
from support_app.services.retrieval import ABSTAIN, lookup_document
from support_app.tools.lookup import lookup
from support_app.workflow.nodes.retrieve import retrieve
from support_app.workflow.nodes.validate import validate_node, route_validation
from support_app.workflow.nodes.finalize import finalize

class NodeTests(OfflineCase):
    def test_retrieve_metadata_and_tool(self):
        result = retrieve({"question": "EXPORT please", "product": "alpha"})
        self.assertEqual(result["retrieved_ids"], ["alpha-guide"])
        self.assertEqual(result["evidence"][0]["source"], "synthetic://support-v1/alpha-guide")
        self.assertEqual(result["tool"], "lookup")
        self.assertIn("question", lookup.args_schema.model_json_schema()["properties"])

    def test_unknown_product_and_unrelated_question(self):
        self.assertEqual(lookup_document("Export Gamma", "gamma"), [])
        self.assertEqual(lookup_document("Reset password", "beta"), [])

    def test_native_generation_and_validation(self):
        evidence = lookup_document("Export Alpha", "alpha")
        candidate = generate("Export Alpha", evidence)
        self.assertTrue(validate(candidate, evidence, "alpha").supported)

    def test_no_evidence_requires_abstention(self):
        self.assertEqual(generate("Price?", []).answer, ABSTAIN)
        self.assertTrue(validate(Candidate(answer=ABSTAIN), [], "alpha").supported)
        self.assertFalse(validate(Candidate(answer="It costs 10"), [], "alpha").supported)

    def test_invalid_foreign_and_unretrieved_citations(self):
        evidence = lookup_document("Export Alpha", "alpha")
        cases = [
            Candidate(answer="Choose Export, then CSV.", citations=[
                Citation(source_id="made-up", quote="Choose Export, then CSV.")]),
            Candidate(answer="Choose Reports, then Download.", citations=[
                Citation(source_id="beta-guide", quote="Choose Reports, then Download.")]),
            Candidate(answer="Choose Export, then CSV."),
            Candidate(answer="Choose Export, then CSV. It is free.", citations=[
                Citation(source_id="alpha-guide", quote="Choose Export, then CSV.")]),
        ]
        for candidate in cases:
            with self.subTest(candidate=candidate):
                self.assertFalse(validate(candidate, evidence, "alpha").supported)

    def test_wrong_product_and_tampered_evidence(self):
        evidence = lookup_document("Export Alpha", "alpha")
        candidate = generate("Export Alpha", evidence)
        self.assertFalse(validate(candidate, evidence, "beta").supported)
        evidence[0]["text"] = "Choose Export, then XML."
        self.assertFalse(validate(candidate, evidence, "alpha").supported)

    def test_judge_cannot_override_failed_deterministic_guardrail(self):
        state = {"candidate": Candidate(answer="Unsupported answer").model_dump(),
                 "evidence": lookup_document("Export Alpha", "alpha"), "product": "alpha"}
        with patch("support_app.workflow.nodes.validate.judge_with_ollama") as judge:
            result = validate_node(state, SimpleNamespace(context=Settings(judge="ollama")))
        judge.assert_not_called()
        self.assertEqual(route_validation(result), "reject")

    def test_finalize_retains_diagnostics_but_hides_bad_answer(self):
        state = {"candidate": Candidate(answer="Unsupported answer").model_dump(),
                 "validation": {"supported": False, "reason": "bad", "metadata": {}},
                 "retrieved_ids": ["alpha-guide"], "tool": "lookup", "evidence": []}
        response = finalize(state)["response"]
        self.assertEqual(response["answer"], ABSTAIN)
        self.assertEqual(response["citations"], [])
        self.assertEqual(response["candidate"]["answer"], "Unsupported answer")

    def test_ollama_adapter_uses_typed_messages_and_structured_candidate(self):
        evidence = lookup_document("Export Alpha", "alpha")
        expected = generate("Export Alpha", evidence)
        with patch("langchain_ollama.ChatOllama") as model:
            structured = model.return_value.with_structured_output.return_value
            structured.invoke.return_value = expected  # Explicit scripted fixture.
            candidate = generate("Export Alpha", evidence, mode="ollama")
            messages = structured.invoke.call_args.args[0]
            self.assertIsInstance(messages[0], SystemMessage)
            self.assertIsInstance(messages[1], HumanMessage)
            self.assertEqual(json.loads(messages[1].content)["evidence"], evidence)
            self.assertTrue(validate(candidate, evidence, "alpha").supported)
