"""Generate two bounded search variants, retrieve each, then deduplicate by ID."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import ChatOllama, OllamaEmbeddings
from pydantic import BaseModel, Field


class QueryVariants(BaseModel):
    queries: list[str] = Field(min_length=2, max_length=2, description="Exactly two short alternative search queries")


def unique_documents(rankings: list[list[Document]]) -> list[Document]:
    """First occurrence wins; this is a union, not a fused relevance ranking."""
    unique: dict[str, Document] = {}
    for matches in rankings:
        for document in matches:
            if not document.id:
                raise ValueError("Multi-query deduplication requires document IDs")
            unique.setdefault(document.id, document)
    return list(unique.values())


def main() -> None:
    documents = [
        Document(id="exports", page_content="Download CSV reports from the exports screen."),
        Document(id="retention", page_content="Exported reports expire after seven days."),
        Document(id="passwords", page_content="Reset passwords using an email link."),
    ]
    store = InMemoryVectorStore(OllamaEmbeddings(model="nomic-embed-text:v1.5"))
    store.add_documents(documents, ids=[document.id for document in documents])
    retriever = store.as_retriever(search_kwargs={"k": 1})
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Produce exactly two short alternative search queries that preserve the "
         "question's intent and constraints. For a question with multiple parts, target a "
         "different part in each query instead of repeating all parts. "
         "Use different wording; do not answer or invent facts."),
        ("human", "{question}"),
    ])
    model = ChatOllama(model="gemma3:4b", temperature=0, num_predict=180, client_kwargs={"timeout": 120})
    generate = prompt | model.with_structured_output(QueryVariants, method="json_schema")

    def query_list(state: dict) -> list[str]:
        variants = generate.invoke({"question": state["question"]})
        # Include the original query. Ignore blanks, bound length, deduplicate.
        candidates = [state["question"], *(query.strip()[:240] for query in variants.queries)]
        return list(dict.fromkeys(query for query in candidates if query))[:3]

    pipeline = (
        RunnablePassthrough.assign(queries=RunnableLambda(query_list))
        | RunnablePassthrough.assign(rankings=RunnableLambda(
            lambda state: retriever.batch(state["queries"], config={"max_concurrency": 2})
        ))
        | RunnablePassthrough.assign(documents=RunnableLambda(
            lambda state: unique_documents(state["rankings"])
        ))
    )
    result = pipeline.invoke({"question": "Where can I download exported reports and when do they expire?"})
    print("Original question:", result["question"])
    for query, matches in zip(result["queries"], result["rankings"], strict=True):
        print("Query:", query, "->", [document.id for document in matches])
    print("Unique IDs:", [document.id for document in result["documents"]])
    print(result.__str__())

if __name__ == "__main__":
    main()

# Observed local variants (generated wording/rankings can vary):
# report download location -> ['exports']; report expiration policy -> ['retention'].
# Original query -> ['retention']; unique IDs -> ['retention', 'exports'].
# Exercise and assessment: this day's README.
