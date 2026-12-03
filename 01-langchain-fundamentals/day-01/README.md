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

## Wrappers, providers and models

Choose a wrapper for the service you call, then select a model served by that
service. The diagram shows alternative routes, not three calls made together.
Our exercise follows the green route and uses only local Ollama.

```mermaid
flowchart TB
    app["Your Python application<br/>model.invoke(question)"]

    subgraph wrappers["LangChain chat-model wrappers"]
        co["ChatOllama<br/>langchain-ollama"]
        ca["ChatOpenAI<br/>langchain-openai"]
        cc["ChatAnthropic<br/>langchain-anthropic"]
    end

    app --> co
    app -.-> ca
    app -.-> cc

    co --> ollama["Ollama server<br/>Local on your Mac"]
    ollama --> gemma["gemma3:4b<br/>Selected in our exercise"]
    ollama -.-> other["Other installed models<br/>Llama or Qwen"]

    ca -.-> openai["OpenAI API<br/>An OpenAI model"]
    cc -.-> anthropic["Anthropic API<br/>A Claude model"]

    classDef active fill:#dcfce7,stroke:#15803d,color:#14532d;
    class app,co,ollama,gemma active;
```

`ChatOllama` is the adapter; Ollama is the server; `gemma3:4b` is the model.
Switching to another installed Ollama model changes the `model` argument,
while the wrapper remains `ChatOllama`:

```python
# Alternative configuration only; the exercise still uses gemma3:4b.
model = ChatOllama(model="llama3.1:8b", temperature=0)
```

The wrappers share the `invoke()` interface, but supported features and
configuration vary by integration and model. We chose `ChatOllama` because
Ollama and a suitable model were already installed, and local inference needs
no paid API. The cloud alternatives are illustrated here without enabling them.

## The request and response in our exercise

This sequence diagram follows one call. `question` is a Python `str`;
`response` is an `AIMessage`; `response.content` is a `str` in this example.
The HTTP exchange is simplified: internally, the adapter can collect streamed
chunks before returning the complete message.

```mermaid
sequenceDiagram
    participant Script as Your Python script
    participant Wrapper as ChatOllama
    participant Server as Local Ollama server
    participant Model as gemma3:4b
    participant Terminal as Terminal

    Note over Script,Wrapper: ChatOllama(...) configures the client
    Script->>Wrapper: invoke(question: str)
    Wrapper->>Server: POST /api/chat (model, messages, options)
    Server->>Model: Generate an answer
    Model-->>Server: Generated tokens
    Server-->>Wrapper: Assistant content and metadata
    Wrapper-->>Script: response: AIMessage
    Script->>Terminal: print(response.content)
    Note over Script,Terminal: invoke() returns the message. print() displays its text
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

## Why does invoke() return an AIMessage?

An answer can contain more than text: the application may also need to know
who produced it, how many tokens were used, and which model generated it.
Returning only a string would discard that structure. LangChain uses message
objects to keep content and metadata together, with a consistent shape across
provider integrations. The available metadata still depends on the provider.

`AIMessage` means an **assistant message**. It represents the model's reply;
it does not run the model. In our script, `response` is a variable referring
to an instance of this class. `response.content` accesses one field on it.
Think of it as a response DTO in PHP: the object holds several fields, and
you choose the field your application needs.

```python
# Illustrative object created manually, without calling any model.
from langchain_core.messages import AIMessage

example = AIMessage(content="LangChain helps connect application components.")
print(type(example).__name__)  # AIMessage
print(example.content)        # LangChain helps connect application components.
```

In the actual exercise, the Ollama integration creates the `AIMessage` from
the server's response, so you do not need to construct or import it yourself.
It is a Python object, not the raw JSON returned by Ollama.

### UML class diagram

This is a simplified view of the installed message/Ollama classes and the
OpenAI and Anthropic alternatives from their official references. Only selected
fields and the string-input form of `invoke()` used in this exercise are shown. Other supported
inputs and inherited methods are omitted. `Content` below means `str` or a
list of strings/content dictionaries. `UsageMetadata` holds token counts when
available. The `type` field identifies the message kind, while Python's
`type(response)` returns its class.

```mermaid
classDiagram
    direction TB

    class BaseMessage {
        +Content content
        +str type
        +dict response_metadata
    }
    class HumanMessage {
        +type = human
    }
    class AIMessage {
        +type = ai
        +UsageMetadata_or_None usage_metadata
        +list tool_calls
    }
    class BaseChatModel {
        <<abstract>>
        +invoke(str question) AIMessage
    }
    class ChatOllama {
        +str model
        +float temperature
    }
    class BaseChatOpenAI {
        +str model_name
    }
    class ChatOpenAI {
    }
    class ChatAnthropic {
        +str model
    }

    BaseChatModel <|-- ChatOllama
    BaseChatModel <|-- BaseChatOpenAI
    BaseChatOpenAI <|-- ChatOpenAI
    BaseChatModel <|-- ChatAnthropic

    BaseMessage <|-- HumanMessage : inherits
    BaseMessage <|-- AIMessage : inherits
    BaseChatModel ..> HumanMessage : normalizes string input
    ChatOllama ..> AIMessage : returns
    ChatOpenAI ..> AIMessage : returns
    ChatAnthropic ..> AIMessage : returns
```

Read the relationships as follows:

- The hollow triangle points toward the parent class. `AIMessage` inherits
  `content` and `response_metadata` from `BaseMessage`.
- `HumanMessage` represents user input. `AIMessage` represents assistant output.
- `BaseChatModel` is the shared abstract class for chat-model integrations.
  `ChatOllama`, `ChatOpenAI` and `ChatAnthropic` are concrete classes you can
  instantiate. `ChatOpenAI` inherits through the intermediate `BaseChatOpenAI`.
- The dotted arrows show usage, not inheritance: each concrete wrapper returns
  an `AIMessage`. A chat-model wrapper is not a message itself.
- The shared `invoke()` method normalizes a string question into a human
  message. Each integration translates the request and response for its provider.
- `usage_metadata` can contain token counts or be `None`. `tool_calls` holds
  tool requests in later lessons; it is empty in this plain-text example.

| Concrete class | Package | Service in this example |
| --- | --- | --- |
| `ChatOllama` | `langchain-ollama` | Local Ollama server |
| `ChatOpenAI` | `langchain-openai` | OpenAI API |
| `ChatAnthropic` | `langchain-anthropic` | Anthropic API |

The shared abstraction lets your application use `model.invoke(question)` and
receive an `AIMessage` with any of these integrations. Provider configuration,
model capabilities and available metadata can still differ. Only the Ollama
integration is installed for this lesson. The alternatives are documented here
without installing packages or making cloud calls.

For our script, the key distinction is:

```text
response                 -> AIMessage object: content plus metadata
response.content         -> str: the answer text in this exercise
response.response_metadata -> dict: provider response information
```

A full `AIMessage` also preserves the assistant identity if used in a later
conversation. Keeping only `.content` keeps the text but loses the rest of
the message structure. This does not automatically create conversation memory.

Understanding check: if you wanted both the answer text and token counts,
would you keep the `AIMessage` object or only its `.content`?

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

- [ChatOllama integration](https://docs.langchain.com/oss/python/integrations/chat/ollama)
- [ChatOpenAI integration](https://docs.langchain.com/oss/python/integrations/chat/openai)
- [ChatAnthropic integration](https://docs.langchain.com/oss/python/integrations/chat/anthropic)

- [LangChain message objects](https://docs.langchain.com/oss/python/langchain/messages)

- [ChatOpenAI class](https://reference.langchain.com/python/langchain-openai/chat_models/base/ChatOpenAI)
- [BaseChatOpenAI class](https://reference.langchain.com/python/langchain-openai/chat_models/base/BaseChatOpenAI)
- [ChatAnthropic class](https://reference.langchain.com/python/langchain-anthropic/chat_models/ChatAnthropic)
