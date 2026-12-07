import os

# Keep inference local and cloud tracing disabled.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_ollama import ChatOllama

model = ChatOllama(
    model="gemma3:4b",
    temperature=0,
    format="json"
)

response = model.invoke(
    'Return this exact JSON: {"name": "Eduardo", "age": 35}'
)

print(response.content)
print(response.response_metadata)
print(response.response_metadata['done'])