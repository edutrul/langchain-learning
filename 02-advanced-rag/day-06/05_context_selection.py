"""Select ranked Documents under a transparent character budget, including labels."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda


def block(document: Document) -> str:
    return f"[{document.id}] source={document.metadata['source']}\n{document.page_content}"


def select_context(request: dict) -> dict:
    """Input: ranked Documents + max_chars. Output: documents, context, used_chars."""
    if request["max_chars"] < 0:
        raise ValueError("max_chars must be non-negative")
    selected, blocks, seen_ids, seen_sources = [], [], set(), set()
    for document in request["documents"]:
        source = document.metadata["source"]
        if document.id in seen_ids or source in seen_sources:
            continue
        candidate_blocks = [*blocks, block(document)]
        if len("\n\n".join(candidate_blocks)) > request["max_chars"]:
            continue  # A later, smaller passage might still fit.
        selected.append(document)
        blocks = candidate_blocks
        seen_ids.add(document.id)
        seen_sources.add(source)
    context = "\n\n".join(blocks)
    return {"documents": selected, "context": context, "used_chars": len(context)}


def main() -> None:
    documents = [
        Document(id="exports", page_content="Download CSV reports from the exports screen.",
                 metadata={"source": "exports.txt"}),
        Document(id="exports-copy", page_content="Exports are available as CSV.",
                 metadata={"source": "exports.txt"}),
        Document(id="oversized", page_content="Extra details. " * 30,
                 metadata={"source": "long.txt"}),
        Document(id="retention", page_content="Reports expire after seven days.",
                 metadata={"source": "retention.txt"}),
    ]
    result = RunnableLambda(select_context).invoke({"documents": documents, "max_chars": 180})
    print("Selected IDs:", [document.id for document in result["documents"]])
    print("Characters including labels:", result["used_chars"], "/ 180")
    print(result["context"])
    print("Zero budget:", select_context({"documents": documents, "max_chars": 0})["documents"])


if __name__ == "__main__":
    main()

# Observed: Selected IDs: ['exports', 'retention']; characters: 141 / 180.
# Zero budget: []. This is a character budget, not tokens. Exercise: README.
