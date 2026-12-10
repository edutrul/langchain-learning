"""Recover a failed workflow from a local SQLite file in a second process.

Run start then resume with the same --db and --thread. No real action executes.
A completed @task result is reused when the enclosing failed node restarts.
With no arguments, run the complete demo in separate processes automatically.
"""

import argparse
from dataclasses import dataclass
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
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

# Manage this function as an individual task. Persist its successful result so that, if the enclosing node fails,
# I can recover that result without executing the function again.
@task
def prepare_receipt(draft: str) -> str:
    print("Receipt task executed")
    return f"receipt:{draft}"  # Deterministic computation, no external effect.


def draft(state: State) -> dict:
    print("Draft node executed")
    return {"draft": state["text"].strip().upper()}


def finish(state: State, runtime: Runtime[RecoveryContext]) -> dict:
    # .result() waits for the task; successful task results can survive node replay.
    future = prepare_receipt(state["draft"])
    # thanks to the decorator @task we can use the .result method.
    receipt = future.result()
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
    parser.add_argument("mode", nargs="?", default="demo",
                        choices=["demo", "start", "inspect", "resume"],
                        help="Default: run start, inspect and resume automatically.")
    parser.add_argument("--db", help="SQLite path; demo uses a fresh temporary database by default.")
    parser.add_argument("--thread", default="recovery-demo")
    args = parser.parse_args()
    if args.mode == "demo":
        # PyCharm's Run button supplies no arguments. Launch each phase in a
        # separate Python process so recovery still demonstrates a real restart.
        with TemporaryDirectory(prefix="langgraph-recovery-") as directory:
            db = args.db or str(Path(directory) / "recovery.sqlite")
            for mode in ["start", "inspect", "resume"]:
                print(f"\n--- {mode.upper()} (separate process) ---", flush=True)
                subprocess.run([sys.executable, str(Path(__file__).resolve()), mode,
                                "--db", db, "--thread", args.thread], check=True)
        return

    path = Path(args.db or ".local/langgraph/recovery.sqlite")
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
