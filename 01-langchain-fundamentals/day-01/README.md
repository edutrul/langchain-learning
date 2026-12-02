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

## What does gemma3:4b mean?

`model="gemma3:4b"` is a Python string identifying the model Ollama should run.
`gemma3` names Google's Gemma 3 model family. The tag after the colon, `4b`,
selects the roughly four-billion-parameter variant. Parameters are learned
numerical weights used during inference. This number is not the download size
in gigabytes. We selected this variant because it was already installed locally.

## What does temperature mean?

When generating each next token, the model assigns scores to possible tokens.
Temperature changes how strongly those scores favor the likely choices during
sampling. Lower positive values concentrate probability on likely tokens;
higher values flatten the distribution, giving less likely tokens more chance.

For a simplified illustration, imagine possible next tokens after "The sky is":

```text
blue    most likely
clear   less likely
purple  much less likely
```

These are invented candidates to illustrate sampling, not measured model output.

- **`0.0`**: choose the highest-scoring token — `blue` in this example.
- **`0.2`**: strongly favor likely tokens, with some randomness.
- **`1.0`**: allow more variation; less likely tokens have a greater chance.

Think "pick the top token" at zero and "allow more variation" at higher
values. More variation can feel creative, but does not guarantee better or
more accurate answers. This choice happens for each next token, repeatedly
throughout generation.

At `temperature=0`, Ollama uses greedy selection: it picks the highest-scoring
next token rather than randomly sampling. This is useful for a predictable
introductory exercise. It does not guarantee correctness or identical output
across different hardware, software versions, or model versions.
Temperature changes generation behavior; it does not retrain the model.

## What does invoke() do?

`invoke` means "execute this component with this input." Here it is a method
on the configured `ChatOllama` object, and the input is our question string.

```text
ChatOllama(...)          -> configure a Python client
model.invoke(question)  -> send question, wait, return AIMessage
print(response.content) -> display the answer text
```

The method converts the string into a human message, calls the local Ollama
chat API through the Ollama Python client, and returns the generated assistant
reply as an `AIMessage`. This is a synchronous call: the next line of our
script waits until the call finishes or raises an error. `invoke()` itself
does not print the answer; the separate `print()` call does that.

The script includes a comment with the response observed in your terminal. It is an example, not a fixed expected output or a stored answer
used by the model. Python ignores the comment when executing the script.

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

- [Ollama model parameters](https://docs.ollama.com/modelfile)
- [Gemma 3 4B model](https://ollama.com/library/gemma3:4b)
