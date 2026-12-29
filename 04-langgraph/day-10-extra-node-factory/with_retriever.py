"""Fábrica de nodos: cómo un nodo recibe algo además del state. Sin modelo ni API key.

    python 04-langgraph/day-10-extra-node-factory/with_retriever.py

LangGraph llama a un nodo solo con el state: nodo(state). Cuando el nodo también necesita un
retriever, una fábrica crea el nodo y deja el retriever guardado dentro (un closure).
"""

from typing import TypedDict

from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    question: str
    documents: list[Document]


class FixedArticleRetriever(BaseRetriever):
    """Un retriever propio. BaseRetriever exige implementar _get_relevant_documents."""

    path: str
    text: str

    def _get_relevant_documents(self, query, *, run_manager) -> list[Document]:
        # Nadie llama a este método por su nombre: lo llama retriever.invoke() (del padre).
        return [Document(self.text, metadata={"path": self.path})]


def make_retrieve(retriever: BaseRetriever):
    """La fábrica. NO es un nodo: construye el nodo y lo devuelve."""

    def retrieve(state: State) -> dict:  # ESTE es el nodo: solo recibe el state
        documents = retriever.invoke(state["question"])  # usa `retriever` sin recibirlo
        return {"documents": documents}

    return retrieve


def build_graph(retriever: BaseRetriever):
    builder = StateGraph(State)
    # make_retrieve(retriever) se ejecuta una vez, aquí, y entrega la función retrieve.
    builder.add_node("retrieve-provisions", make_retrieve(retriever))
    builder.add_edge(START, "retrieve-provisions")
    builder.add_edge("retrieve-provisions", END)
    return builder.compile()


if __name__ == "__main__":
    fixed_article_retriever = FixedArticleRetriever(path="194", text="Su mandato es revocable, conforme a ley.")
    graph = build_graph(fixed_article_retriever)
    question = "¿Puedo pedir que saquen a un alcalde antes de que termine su periodo?"
    result = graph.invoke({"question": question})
    print("question..:", question)
    print("answer...:")
    for document in result["documents"]:
        print("  ", document.metadata["path"], "->", document.page_content)
