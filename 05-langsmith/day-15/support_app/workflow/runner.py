"""One application runner shared by CLI, offline evaluation and monitoring."""
from uuid import uuid4
from support_app.observability.tracing import trace_scope
from langsmith import traceable
from support_app.config import Settings
from support_app.persistence.checkpointer import checkpoint_store
from support_app.workflow.graph import build_graph

@traceable(name="support-graph")
def run_graph(inputs: dict, *, settings: Settings | None = None) -> dict:
    settings = settings or Settings()
    thread_id = inputs.get("thread_id") or str(uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    with trace_scope(settings.cloud):
        with checkpoint_store(settings.db_path) as saver:
            graph = build_graph(saver)
            state = graph.invoke({"question": inputs["question"], "product": inputs["product"]},
                                 config, context=settings, durability="sync")
    return {**state["response"], "thread_id": thread_id}

def inspect_thread(db_path, thread_id):
    with checkpoint_store(db_path) as saver:
        graph = build_graph(saver)
        snapshot = graph.get_state({"configurable": {"thread_id": thread_id}})
        return {"values": snapshot.values, "next": list(snapshot.next),
                "checkpoint_count": len(list(graph.get_state_history(
                    {"configurable": {"thread_id": thread_id}})))}

def resume_graph(db_path, thread_id, settings=None):
    settings = settings or Settings(db_path=db_path)
    with trace_scope(settings.cloud):
        with checkpoint_store(db_path) as saver:
            graph = build_graph(saver)
            state = graph.invoke(None, {"configurable": {"thread_id": thread_id}},
                                 context=settings, durability="sync")
            return state["response"]
