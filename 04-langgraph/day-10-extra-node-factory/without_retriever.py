"""Paso 1: el mismo grafo SIN retriever, o sea SIN fábrica. Compara con with_retriever.py.

    python 04-langgraph/day-10-extra-node-factory/without_retriever.py

El nodo solo necesita el state, así que le entregas la función misma a add_node.
"""

from typing import TypedDict

from langchain_core.documents import Document
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    question: str
    documents: list[Document]


def retrieve(state: State) -> dict:  # el nodo: LangGraph llama retrieve(state)
    # No hay con qué buscar: el artículo está escrito aquí, sea cual sea la pregunta.
    article = Document("Su mandato es revocable, conforme a ley.", metadata={"path": "194"})
    return {"documents": [article]}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("retrieve-provisions", retrieve)  # sin paréntesis: pasas la función
    builder.add_edge(START, "retrieve-provisions")
    builder.add_edge("retrieve-provisions", END)
    return builder.compile()


if __name__ == "__main__":
    graph = build_graph()
    question = "¿Puedo pedir que saquen a un alcalde antes de que termine su periodo?"
    result = graph.invoke({"question": question})
    for document in result["documents"]:
        print(document.metadata["path"], "->", document.page_content)
