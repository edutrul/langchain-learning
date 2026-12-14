"""One thread per lookup. Use inspect before resuming."""
import argparse
import json
import time
import sys
from contextlib import closing
from pathlib import Path

from workflow import build
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from langsmith import Client, trace, tracing_context
from langsmith.schemas import LangSmithInfo

DB = Path(__file__).resolve().parents[1] / ".local/langgraph/chanin.sqlite"


def execute(graph, config, payload):
    # Trace only the operation summary. Keep graph data out of LangSmith inputs.
    with closing(Client(api_url="http://127.0.0.1:1", api_key="local-only",
                        auto_batch_tracing=False, info=LangSmithInfo())) as client:
        with tracing_context(enabled="local", client=client):
            with trace("chanin-summary", inputs={"resume": isinstance(payload, Command)}) as run:
                start = time.perf_counter()
                with tracing_context(enabled=False):
                    result = graph.invoke(payload, config)
                elapsed = round((time.perf_counter() - start) * 1000)
                summary = {"mode": result["mode"], "status": result["status"],
                           "attempts": result.get("attempts", 0), "ms": elapsed}
                run.end(outputs=summary)
    print(json.dumps({"local_run": str(run.id), **run.outputs}), file=sys.stderr)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DB)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("index-pages")
    commands.add_parser("index-passages")
    commands.add_parser("evaluate-passages")
    commands.add_parser("evaluate-locations")
    commands.add_parser("evaluate-pages")
    pages = commands.add_parser("search-pages")
    pages.add_argument("query")
    pages.add_argument("--family", choices=["AA", "HC"])
    pages.add_argument("--method", choices=["bm25", "cosine", "rrf"], default="rrf")
    pages.add_argument("--passages", action="store_true", help="Rank shorter spans and group by page")
    pages.add_argument("--show-text", action="store_true",
                       help="Print public passage text locally. It may contain party names.")
    start = commands.add_parser("start")
    locate = commands.add_parser("locate", help="Check a literal TC phrase for review")
    locate.add_argument("thread")
    locate.add_argument("phrase")
    locate.add_argument("--family", choices=["AA", "HC", "all"], default="all")
    start.add_argument("thread")
    start.add_argument("question")
    start.add_argument("--mode", choices=["offline", "ollama"], default="offline")
    start.add_argument("--spij", help="Trusted local SPIJ server.js (uses network)")
    commands.add_parser("inspect").add_argument("thread")
    resume = commands.add_parser("resume")
    resume.add_argument("thread")
    resume.add_argument("decision", choices=["approve", "reject"])
    args = parser.parse_args()
    if args.action == "evaluate-locations":
        from evaluate import evaluate_locations
        return evaluate_locations()
    if args.action in ("index-passages", "evaluate-passages"):
        import passages
        if args.action == "index-passages":
            return passages.build()
        return passages.benchmark()
    if args.action in ("index-pages", "evaluate-pages", "search-pages"):
        import pages as tc
        if args.action == "index-pages":
            return tc.build()
        if args.action == "evaluate-pages":
            return tc.benchmark()
        if args.passages:
            import passages
            return passages.search(args.query, args.family, args.method, args.show_text)
        if args.show_text:
            parser.error("--show-text requires --passages")
        return tc.search_pages(args.query, args.family, args.method)
    if not args.thread.strip():
        parser.error("Empty thread ID")
    args.db.parent.mkdir(parents=True, exist_ok=True)
    config = {"configurable": {"thread_id": args.thread}}
    with SqliteSaver.from_conn_string(str(args.db)) as saver:
        graph = build(saver)
        before = graph.get_state(config)
        if args.action in ("start", "locate"):
            if before.values:
                parser.error("Use a fresh thread ID")
            if args.action == "locate":
                payload = {"question": args.phrase, "lookup": args.family, "mode": "offline"}
            else:
                payload = {"question": args.question, "mode": args.mode, "server": args.spij or ""}
            execute(graph, config, payload)
        elif not before.values:
            parser.error("Unknown thread")
        elif args.action == "resume":
            if before.next != ("review",) or not before.interrupts:
                parser.error("No pending review")
            execute(graph, config, Command(resume=args.decision))
        snapshot = graph.get_state(config)
        history = list(graph.get_state_history(config))
        steps = [{"at": item.created_at, "next": item.next} for item in reversed(history)]
        print(json.dumps({"next": snapshot.next, **snapshot.values, "history": steps},
                         indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
