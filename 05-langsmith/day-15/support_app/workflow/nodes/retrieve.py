"""Retrieve evidence through the separately defined tool."""
from support_app.tools.lookup import lookup
from support_app.workflow.state import SupportState

def retrieve(state: SupportState) -> dict:
    evidence = lookup.invoke({"question": state["question"], "product": state["product"]})
    return {"evidence": evidence, "retrieved_ids": [doc["id"] for doc in evidence],
            "tool": "lookup" if evidence else "none"}
