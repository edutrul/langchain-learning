import os

# Keep inference local and cloud tracing disabled.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_ollama import ChatOllama

model = ChatOllama(
    model="gemma3:4b"
)

response = model.invoke(
    "Extract metadata from this question: "
    "How do I configure authentication in Drupal 10?"
)

print(response.content)