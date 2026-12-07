
"""
Objective: Understand prompts, chat models and structured output.

Requires local Ollama with gemma3:4b.
"""

import os

# Keep inference local and cloud tracing disabled.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field


# This class defines the required fields. It does NOT generate their values.
class Relevance(BaseModel):
    score: int = Field(ge=0, le=3)
    reason: str


prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "Evaluate how directly the passage answers the question. "
        "Score from 0 (irrelevant) to 3 (direct answer). "
        "Give one short reason for your score."
    ),
    (
        "human",
        "Question: {question}\nPassage: {passage}"
    )
])

model = ChatOllama(
    model="gemma3:4b",
    temperature=0
)

request = {
    "question": "How do I download a CSV report?",
    "passage": "Download CSV reports from the exports screen."
}


# CASE 1: Prompt only.
# No LLM invocation.

print("\n=== PROMPT ONLY ===")

messages = prompt.invoke(request)

print(messages)
print("Type:", type(messages).__name__)


# CASE 2: Regular LLM response.

print("\n=== REGULAR RESPONSE ===")

chain = prompt | model

response = chain.invoke(request)

print(response.content)
print("Type:", type(response).__name__)


# CASE 3: Structured LLM response.

print("\n=== STRUCTURED RESPONSE ===")

# Tell Ollama which structure to generate, then parse and validate its output.
# Creating this wrapper does not call the model.
structured_model = model.with_structured_output(
    Relevance,
    method="json_schema"
)

chain = prompt | structured_model

# The LLM generates score and reason here. Pydantic validates the generated data.
# Illustrative JSON: {"score": 3, "reason": "The passage explains CSV downloads."}
# The returned value is a Relevance instance, not an AIMessage.
response = chain.invoke(request)

print(response)
print("Type:", type(response).__name__)

print("Score:", response.score)
print("Reason:", response.reason)


# ARCHITECTURE:
#
# dict
#   |
# ChatPromptTemplate
#   |
# ChatPromptValue
#   |
# ChatOllama + structured output
#   |
# Relevance (Pydantic model)
#
# Structured output provides a predictable data contract.
# Pydantic validates the structure, not factual accuracy.
