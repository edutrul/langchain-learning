"""A real quote can be paired with the wrong topic."""
from workflow import BY_TOPIC, scripted, verify

state = {"intent": {"route": "jurisprudence", "topic": "preventivo"},
         "evidence": [BY_TOPIC["preventivo"]], "attempts": 1}
state["draft"] = scripted(state).model_dump()
print(verify(state))
state["draft"]["citations"][0]["topic"] = "correctivo"
print(verify(state))
