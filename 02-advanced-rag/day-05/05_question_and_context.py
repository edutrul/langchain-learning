"""Keep the original question while adding Documents, formatted context and sources."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda, RunnablePassthrough


def format_context(documents: list[Document]) -> str:
    """Use stable citation labels and keep the filename beside each passage."""
    return "\n\n".join(
        f"[{document.id}] source={document.metadata['source']}\n{document.page_content}"
        for document in documents
    )


def main() -> None:
    documents = [
        Document(id="exports", page_content="Download CSV reports from the exports screen.",
                 metadata={"source": "exports.txt"}),
        Document(id="retention", page_content="Exported reports expire after seven days.",
                 metadata={"source": "retention.txt"}),
    ]
    request = {"question": "How do I download a CSV report?", "documents": documents}
    # Plain Python: dict unpacking preserves the existing fields.
    native = {**request, "context": format_context(documents)}
    # Each assign reads its INPUT dictionary. Dependent additions need separate steps.
    pipeline = RunnablePassthrough.assign(
        context=RunnableLambda(lambda state: format_context(state["documents"])),
        sources=RunnableLambda(lambda state: list(dict.fromkeys(
            document.metadata["source"] for document in state["documents"]
        ))),
    )
    result = pipeline.invoke(request)
    print("Question:", result["question"])
    print("Context:\n" + result["context"])
    print("Sources:", result["sources"])
    print("Same context as native:", result["context"] == native["context"])
    print("Input keys unchanged:", sorted(request))


if __name__ == "__main__":
    main()

# Observed output: Sources: ['exports.txt', 'retention.txt'].
# Same context as native: True. Input keys unchanged: ['documents', 'question'].
# Exercise and assessment: this day's README.
