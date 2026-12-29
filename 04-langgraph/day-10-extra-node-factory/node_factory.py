"""Node factory: how a LangGraph node gets something besides the state. No model, no API key.

    python 04-langgraph/day-10-extra-node-factory/node_factory.py

LangGraph calls a node with the state only: node(state). When the node also needs a
retriever, a factory creates the node and keeps the retriever inside it (a closure).
"""

from typing import TypedDict

from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    question: str
    documents: list[Document]


class FixedArticleRetriever(BaseRetriever):
    """A custom retriever. BaseRetriever requires _get_relevant_documents."""

    path: str
    text: str

    def _get_relevant_documents(self, query, *, run_manager) -> list[Document]:
        # Nobody calls this method by name: the parent's retriever.invoke() does.
        return [Document(self.text, metadata={"path": self.path})]


def make_retrieve(retriever: BaseRetriever):
    """The factory. It is NOT a node: it builds the node and returns it."""

    def retrieve(state: State) -> dict:  # THIS is the node: it only receives the state
        documents = retriever.invoke(state["question"])  # uses `retriever` from outside
        return {"documents": documents}

    return retrieve


def build_graph(retriever: BaseRetriever):
    builder = StateGraph(State)
    # make_retrieve(retriever) runs once, here, and hands over the retrieve function.
    builder.add_node("retrieve-provisions", make_retrieve(retriever))
    builder.add_edge(START, "retrieve-provisions")
    builder.add_edge("retrieve-provisions", END)
    return builder.compile()


if __name__ == "__main__":
    retriever = FixedArticleRetriever(
        path="194", text="A mayor's mandate is revocable, as the law says."
    )
    graph = build_graph(retriever)
    result = graph.invoke({"question": "Can I ask to remove a mayor before the term ends?"})
    for document in result["documents"]:
        print(document.metadata["path"], "->", document.page_content)
