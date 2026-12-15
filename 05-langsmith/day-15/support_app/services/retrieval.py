"""Synthetic Day 14 documentation, kept independent of graph orchestration."""
DOCUMENTS = {
    "alpha-guide": {"product": "alpha", "text": "Choose Export, then CSV.",
                    "source": "synthetic://support-v1/alpha-guide"},
    "beta-guide": {"product": "beta", "text": "Choose Reports, then Download.",
                   "source": "synthetic://support-v1/beta-guide"},
}
ABSTAIN = "I do not have supported documentation."

def lookup_document(question: str, product: str) -> list[dict]:
    """Return matching evidence with provenance, or no evidence."""
    source_id = f"{product}-guide"
    if "export" not in question.casefold() or source_id not in DOCUMENTS:
        return []
    return [{"id": source_id, **DOCUMENTS[source_id]}]
