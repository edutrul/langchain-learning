import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

prompt = ChatPromptTemplate.from_template("Explain {topic} in one sentence.")
model = ChatOllama(model="gemma3:4b")

# | connects the steps: prompt's output -> model's input.
# Python lets classes customize |; LangChain uses it to build a sequence.
# This line builds the connection. It does not call the model yet.
chain = prompt | model

# dict -> prompt -> StringPromptValue -> model -> AIMessage
result = chain.invoke({"topic": "Drupal"})
print(result.content)

# Alternative WITHOUT |: pass the output to the next step yourself.
# Uncomment these lines to try it. Running both versions calls Ollama twice.
# formatted_prompt = prompt.invoke({"topic": "Drupal"})  # StringPromptValue
# result = model.invoke(formatted_prompt)                # AIMessage
# print(result.content)
