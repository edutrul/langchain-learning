
"""
Objective:
- Understand structured output with Pydantic.
- Define the semantic meaning of each field.
- Compare raw LLM output against validated Python objects.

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


class Relevance(BaseModel):

    eva: int = Field(
        ge=0,
        le=10,
        description="Relevance score from 0 to 10"
    )

    eva5: int = Field(
        ge=0,
        le=5,
        description="The same relevance score converted to a 0-5 scale"
    )

    eva3: int = Field(
        ge=0,
        le=3,
        description="The same relevance score converted to a 0-3 scale"
    )

    reason: str = Field(
        description="Explain why the passage is relevant or irrelevant"
    )

    respuesta: str = Field(
        description="Answer the original question using the passage"
    )


# === PROMPT ===

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Evaluate how directly the passage answers the question.

        Fill the output fields as follows:

        - eva: Relevance score from 0 to 10.
        - eva5: Convert eva proportionally to a scale from 0 to 5.
        - eva3: Convert eva proportionally to a scale from 0 to 3.
        - reason: Explain why the passage is relevant.
        - respuesta: Answer the original question using the passage.

        Round converted scores to the nearest integer.

        The respuesta field must contain the actual answer,
        not a relevance score or an evaluation explanation.

        If the passage does not contain the answer,
        say "Insufficient information".
        """
    ),
    (
        "human",
        "Question: {question}\nPassage: {passage}"
    )
])


# === MODEL ===

model = ChatOllama(
    model="gemma3:4b",
    temperature=0
)

request = {
    "question": "How do I download a CSV report?",
    "passage": "Download CSV reports from the exports screen."
}


# === STRUCTURED OUTPUT ===

structured_model = model.with_structured_output(
    Relevance,
    method="json_schema",
    include_raw=True
)

chain = prompt | structured_model

response = chain.invoke(request)


# === RAW RESPONSE ===

print("\n=== RAW LLM RESPONSE ===")

print(response["raw"].content)


# === VALIDATION ===

if response["parsing_error"] is not None:
    raise response["parsing_error"]

result = response["parsed"]


# === PYDANTIC OBJECT ===

print("\n=== VALIDATED RESPONSE ===")

print("Type:", type(result).__name__)

print("Score 10:", result.eva)
print("Score 5:", result.eva5)
print("Score 3:", result.eva3)
print("Reason:", result.reason)
print("Respuesta:", result.respuesta)


# === JSON SCHEMA ===

print("\n=== JSON SCHEMA ===")

print(json.dumps(
    Relevance.model_json_schema(),
    indent=4
))


# ARCHITECTURE:
#
# Pydantic class
#       |
# JSON Schema + Prompt
#       |
# Ollama / LLM
#       |
# Generated JSON
#       |
# Pydantic validation
#       |
# Relevance instance
#
# Field names and descriptions communicate semantic intent.
# Field constraints validate allowed values.
# The LLM generates the values through inference.
# Pydantic maps and validates those values deterministically.
#
# Valid structure does not guarantee semantic correctness.
