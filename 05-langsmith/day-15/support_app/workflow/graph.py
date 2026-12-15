"""Graph wiring only; business behavior lives in nodes and services."""
from langgraph.graph import START, END, StateGraph
from support_app.config import Settings
from support_app.workflow.state import SupportState
from support_app.workflow.nodes.retrieve import retrieve
from support_app.workflow.nodes.generate import generate_node
from support_app.workflow.nodes.validate import validate_node, route_validation
from support_app.workflow.nodes.finalize import finalize, mark_abstention

def build_graph(checkpointer):
    builder = StateGraph(SupportState, context_schema=Settings)
    builder.add_node("retrieve", retrieve)
    builder.add_node("generate", generate_node)
    builder.add_node("validate", validate_node)
    builder.add_node("abstain", mark_abstention)
    builder.add_node("finalize", finalize)
    builder.add_edge(START, "retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_edge("generate", "validate")
    builder.add_conditional_edges("validate", route_validation,
                                  {"accept": "finalize", "reject": "abstain"})
    builder.add_edge("abstain", "finalize")
    builder.add_edge("finalize", END)
    return builder.compile(checkpointer=checkpointer)
