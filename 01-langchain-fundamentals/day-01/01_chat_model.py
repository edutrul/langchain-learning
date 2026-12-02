from langchain_ollama import ChatOllama

# Use a model already installed in local Ollama.
model = ChatOllama(model="gemma3:4b", temperature=0)

# Send a string and receive an AIMessage containing the model's answer.
response = model.invoke("Explain LangChain in one sentence.")

# Print the generated text from that message.
print(response.content)
