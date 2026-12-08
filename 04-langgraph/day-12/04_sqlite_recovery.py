"""Recover a failed workflow from a local SQLite file in a second process.

Run start then resume with the same --db and --thread. No real action executes.
A completed @task result is reused when the enclosing failed node restarts.
"""

import argparse
from dataclasses import dataclass
import os
from pathlib import Path
from typing import TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.func import task
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime


@dataclass
class RecoveryContext:
    fail: bool = False


class State(TypedDict):
    text: str
    draft: str
    receipt: str


@task
def prepare_receipt(draft: str) -> str:
    print("Receipt task executed")
    return f"receipt:{draft}"  # Deterministic computation, no external effect.


def draft(state: State) -> dict:
    print("Draft node executed")
    return {"draft": state["text"].strip().upper()}


def finish(state: State, runtime: Runtime[RecoveryContext]) -> dict:
    # .result() waits for the task; successful task results can survive node replay.
    receipt = prepare_receipt(state["draft"]).result()
    if runtime.context.fail:
        raise RuntimeError("Simulated failure after receipt task")
    return {"receipt": receipt}


def build_graph(checkpointer):
    builder = StateGraph(State, context_schema=RecoveryContext)
    builder.add_node("draft", draft)
    builder.add_node("finish", finish)
    builder.add_edge(START, "draft")
    builder.add_edge("draft", "finish")
    builder.add_edge("finish", END)
    return builder.compile(checkpointer=checkpointer)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["start", "inspect", "resume"])
    parser.add_argument("--db", default=".local/langgraph/recovery.sqlite")
    parser.add_argument("--thread", default="recovery-demo")
    args = parser.parse_args()
    path = Path(args.db)
    path.parent.mkdir(parents=True, exist_ok=True)
    config = {"configurable": {"thread_id": args.thread}}
    with SqliteSaver.from_conn_string(str(path)) as saver:
        graph = build_graph(saver)
        snapshot = graph.get_state(config)
        if args.mode == "start":
            if snapshot.values:
                parser.error("Thread already exists; choose a new --thread for a fresh demo.")
            try:
                graph.invoke({"text": "  alpha export  "}, config,
                             context=RecoveryContext(fail=True), durability="sync")
            except RuntimeError as error:
                if str(error) != "Simulated failure after receipt task":
                    raise
                print("Expected failure:", error)
        elif args.mode == "resume":
            if snapshot.next != ("finish",):
                parser.error("No failed finish node; run start with this --db and --thread first.")
            # None resumes pending work; a new input dictionary would start a new turn.
            result = graph.invoke(None, config, context=RecoveryContext(), durability="sync")
            print("Receipt:", result["receipt"])
        else:
            print("Saved state:", snapshot.values)
        print("Pending nodes:", graph.get_state(config).next)


if __name__ == "__main__":
    main()
