"""Production-style execution: call the workflow, never evaluate() here."""
import argparse
from support_app.config import configured
from support_app.observability.tracing import trace_scope
from support_app.workflow.runner import run_graph

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ollama", action="store_true")
    parser.add_argument("--judge", action="store_true")
    parser.add_argument("--cloud", action="store_true", help="Explicitly upload synthetic traces")
    args = parser.parse_args()
    settings = configured(cloud=args.cloud,
                          generator="ollama" if args.ollama else "deterministic",
                          judge="ollama" if args.judge else "deterministic")
    inputs = {"question": "How do I export Alpha?", "product": "alpha"}
    print("inputs:", inputs)
    with trace_scope(settings.cloud):
        response = run_graph(inputs, settings=settings)
    print("Answer:", response["answer"])
    print("Citations:", response["citations"])
    print("Status:", response["status"])
    print("Thread:", response["thread_id"])

if __name__ == "__main__":
    main()
