"""A reusable LangChain tool; the graph chooses when to call it."""
from langchain_core.tools import tool
from support_app.services.retrieval import lookup_document

@tool
def lookup(question: str, product: str) -> list[dict]:
    """Look up synthetic export documentation for Alpha or Beta."""
    return lookup_document(question, product)
