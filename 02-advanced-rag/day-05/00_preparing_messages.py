import os

# Keep inference local and cloud tracing disabled.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a senior Drupal developer."),
    ("human", "Hello {name} your age is: {age}")
])

result = prompt.invoke({"name": "Eduardo", "age": 35})

print(result)
