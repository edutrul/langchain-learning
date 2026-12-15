"""Four synthetic answers: .env configuration, LangGraph, traces and evaluation."""

from contextlib import closing
from pathlib import Path
from typing import TypedDict
from uuid import uuid4

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph
from langsmith import Client, evaluate, traceable, tracing_context

from evaluators import exact_answer
from lab_data import ABSTAIN, DOCUMENTS


class SupportState(TypedDict):
    question: str
    product: str
    source_id: str
    answer: str


@traceable(name="lookup-support-document", run_type="tool")
def lookup(question: str, product: str) -> str:
    """Return a supported source ID, or an empty string for abstention."""
    source_id = f"{product}-guide"
    return source_id if "export" in question.casefold() and source_id in DOCUMENTS else ""


def retrieve(state: SupportState) -> dict:
    source_id = lookup(state["question"], state["product"])
    return {"source_id": source_id}


def answer(state: SupportState) -> dict:
    document = DOCUMENTS.get(state["source_id"])
    return {"answer": document["text"] if document else ABSTAIN}


builder = StateGraph(SupportState)
builder.add_node("retrieve", retrieve)
builder.add_node("answer", answer)
builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "answer")
builder.add_edge("answer", END)
graph = builder.compile()


@traceable(name="support-graph")
def run_graph(inputs: dict) -> dict:
    # Keep intermediate values visible in your debugger.
    initial_state = {"question": inputs["question"], "product": inputs["product"]}
    final_state = graph.invoke(initial_state)
    return {"answer": final_state["answer"]}


def main():
    # Find the root .env regardless of the terminal's working directory.
    # Existing process variables take precedence; never print the key.
    env_path = Path(__file__).resolve().parents[2] / ".env"
    load_dotenv(env_path, override=False)
    # Define the inputs and expected answers directly for this exercise.
    examples = [
        {
            "inputs": {"question": "How do I export Alpha?", "product": "alpha"},
            "outputs": {"answer": "Choose Export, then CSV."},
        },
        {
            "inputs": {"question": "EXPORT please", "product": "alpha"},
            "outputs": {"answer": "Choose Export, then CSV."},
        },
        {
            "inputs": {"question": "Export Beta", "product": "beta"},
            "outputs": {"answer": "Choose Reports, then Download."},
        },
        {
            "inputs": {"question": "What is the price?", "product": "alpha"},
            "outputs": {"answer": "I do not have supported documentation."},
        },
    ]

    # The SDK reads the API key and endpoint directly from the environment.
    with closing(Client()) as client:
        with tracing_context(enabled=True, client=client):
            dataset = client.create_dataset(
                dataset_name=f"learning-graph-{uuid4().hex[:8]}",
                description="Four synthetic support cases; no private data.",
            )
            client.create_examples(dataset_id=dataset.id, examples=[
                {"inputs": example["inputs"], "reference_outputs": example["outputs"]}
                for example in examples
            ])
            results = evaluate(
                run_graph, data=dataset.id, evaluators=[exact_answer],
                client=client, experiment_prefix="support-graph", max_concurrency=0,
            )
            for result in results:
                example = result["example"]
                run = result["run"]
                print(example.inputs["question"], "->", run.outputs["answer"])
            print("Experiment:", results.experiment_name)


if __name__ == "__main__":
    main()
