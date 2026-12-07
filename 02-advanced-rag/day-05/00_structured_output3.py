
"""
Objective:
- Extract structured metadata from a user question.
- Inspect the raw LLM response.
- Compare raw JSON against validated Pydantic objects.

Requires local Ollama with gemma3:4b.
"""

import json

import os

# Keep inference local and cloud tracing disabled.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field


# === DATA CONTRACT ===

class QueryAnalysis(BaseModel):

    question: str = Field(
        description="Original user question"
    )

    product: str = Field(
        description="Software product mentioned in the question"
    )

    version: int | None = Field(
        description="Software version, or null if not specified"
    )

    category: str = Field(
        description="Main technical category"
    )

    keywords: list[str] = Field(
        description="Relevant keywords for lexical search"
    )

    search_query: str = Field(
        description="Optimized query for document retrieval"
    )


# === PROMPT ===

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a query analysis engine. "
        "Extract metadata from the user question. "
        "Do not invent software versions."
    ),
    (
        "human",
        "{question}"
    )
])


# === MODEL ===

model = ChatOllama(
    model="gemma3:4b",
    temperature=0
)


# === STRUCTURED OUTPUT ===

# include_raw=True preserves the original AIMessage
# alongside the parsed Pydantic object.

structured_model = model.with_structured_output(
    QueryAnalysis,
    method="json_schema",
    include_raw=True
)

chain = prompt | structured_model

request = {
    "question": "How do I configure authentication in Drupal 10?"
}

response = chain.invoke(request)


# === CASE 1: RAW JSON CONTENT ===

print("\n=== RAW JSON CONTENT ===")

print(response["raw"].content)


# === CASE 2: COMPLETE AI MESSAGE ===

# Includes content, available token usage,
# model information and response metadata.

print("\n=== COMPLETE AI MESSAGE ===")

print(response["raw"].model_dump_json(indent=4))


# === CASE 3: PARSING VALIDATION ===

print("\n=== PARSING ERROR ===")

print(response["parsing_error"])

if response["parsing_error"] is not None:
    raise response["parsing_error"]


# === CASE 4: PYDANTIC OBJECT ===

print("\n=== VALIDATED OBJECT ===")

result = response["parsed"]

print("Type:", type(result).__name__)

print("Question:", result.question)
print("Product:", result.product)
print("Version:", result.version)
print("Category:", result.category)
print("Keywords:", result.keywords)
print("Search query:", result.search_query)


# === CASE 5: PYDANTIC TO DICTIONARY ===

print("\n=== PYTHON DICTIONARY ===")

print(result.model_dump())


# === CASE 6: PYDANTIC TO JSON ===

print("\n=== SERIALIZED JSON ===")

print(result.model_dump_json(indent=4))


# === CASE 7: JSON SCHEMA ===

print("\n=== JSON SCHEMA ===")

print(json.dumps(
    QueryAnalysis.model_json_schema(),
    indent=4
))


# ARCHITECTURE:
#
# User question
#       |
# ChatPromptTemplate
#       |
# ChatOllama + JSON Schema
#       |
# Raw AIMessage
#       |
# Pydantic validation
#       |
# QueryAnalysis object
#       |
# Taxonomy resolution / Metadata filtering
#       |
# Hybrid retrieval (future integration)
#
# The LLM infers the values semantically.
# Pydantic maps and validates them deterministically.
