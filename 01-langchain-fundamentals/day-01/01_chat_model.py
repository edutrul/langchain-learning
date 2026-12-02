from langchain_ollama import ChatOllama

# gemma3:4b selects Google's Gemma 3 model, roughly 4 billion parameters.
# Temperature controls randomness at each next-token selection.
# Example after "The sky is ...": blue (highest score), clear, purple.
# These candidates illustrate the idea; they are not measured model scores.
# 0.0: choose the highest-scoring token (blue in this example).
# 0.2: strongly favor likely tokens, with some randomness.
# 1.0: allow more variation; less likely tokens have a greater chance.
# More variation can feel creative, but does not guarantee quality or accuracy.
# This configures a client; it does not generate an answer yet.
model = ChatOllama(model="gemma3:4b", temperature=0)

# invoke() sends this question to local Ollama and waits for the full answer.
# Input: str. Output: AIMessage (generated content plus metadata).
response = model.invoke("Explain LangChain in one sentence.")

# Print the generated text from that message.
print(response.content)

# Output observed in your terminal (wording may vary between runs):
# LangChain is a framework that simplifies the development of applications
# powered by large language models (LLMs) by providing tools and abstractions
# for connecting LLMs to external data and sources, enabling more complex and
# useful interactions.
