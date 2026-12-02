# Day 1 — First local chat model call

## The problem

Calling each model provider directly requires handling its request format and
response structure. A shared interface lets application code call different
providers through familiar methods and message types. Provider capabilities
and configuration still vary.

## The components

`ChatOllama` is the LangChain adapter for Ollama chat models. It is a Python
client, not the model itself. Ollama runs the selected model locally.
The broader ChatModel abstraction provides a common interface for chat input
and assistant output across integrations.

```text
Question (str)
    -> ChatOllama.invoke()
    -> Ollama Python client
    -> HTTP POST http://localhost:11434/api/chat
    -> gemma3:4b generates locally
    -> Ollama response data
    -> AIMessage
    -> response.content (str in this exercise)
    -> print() writes text to the terminal and returns None
```

## Read the script

1. `from langchain_ollama import ChatOllama` imports the integration class.
2. `ChatOllama(...)` creates a configured client object. It does not generate
   an answer. `model` is an installed Ollama model name; `temperature=0`
   reduces sampling randomness without guaranteeing identical results everywhere.
3. `model.invoke(...)` accepts our question as a Python string. LangChain
   treats it as a human message, converts it to Ollama's request format, and
   sends the model name, messages and generation options to the local server.
4. Ollama loads the model if needed, runs inference, and returns assistant
   content plus execution information. This integration can collect streamed
   HTTP response chunks internally; `invoke()` waits and returns one complete
   `AIMessage` to our code.
5. `response` is that `AIMessage`: the assistant reply represented as a Python
   object, including content and metadata such as token usage when available.
   `response.content` selects its content field. For this plain text example,
   the value is a string. Other integrations can use lists of content blocks.
6. `print(response.content)` displays only the generated content. Printing
   `response` would display the message object's representation, including
   fields beyond the answer text.

Ollama's `/api/chat` endpoint accepts JSON with a `model` string and `messages`
array. Each message includes a role and content. The response contains the
assistant message and information such as generation duration and token counts.
The model's answer is generated text, not an authoritative definition.

## Execute

From the repository root, with Ollama running:

```bash
source .venv/bin/activate
python 01-langchain-fundamentals/day-01/01_chat_model.py
```

## Your independent exercise

Run the script and read the result. Then change only the question to ask for
a one-sentence explanation of a familiar software concept, run it again, and
observe what changes. Leave the model and call structure as they are for now.

## Understanding check

1. Which component runs the model: ChatOllama or the Ollama server?
2. What is the Python type of `response`, and how does it differ from
   `response.content` in this script?
3. Does constructing `ChatOllama(...)` generate text, or does that happen
   when `invoke()` runs?

Stop here. The next exercise is created only after your feedback and confirmation.

## Sources

- [Official ChatOllama reference](https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama)
- [Official Ollama chat API](https://docs.ollama.com/api/chat)
