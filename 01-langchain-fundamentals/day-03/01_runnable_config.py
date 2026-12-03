from langchain_core.runnables import RunnableConfig, RunnableLambda


# Plain Python logic: input str -> output str. No model is involved.
def clean_title(text: str) -> str:
    """Remove surrounding whitespace and convert a title to uppercase."""
    return text.strip().upper()


def clean_title_with_config(text: str, config: RunnableConfig) -> str:
    """Show execution labels, then apply the same plain Python logic.

    text is the task input. config is a separate execution-settings dictionary.
    This example only reads its tags and metadata, so they do not change the
    returned title. LangChain supplies config to this parameter when invoked.
    """
    # .get(key, default) reads a dictionary value, with a fallback if absent.
    print("Tags:", config.get("tags", []))
    print("Metadata:", config.get("metadata", {}))
    return clean_title(text)


# Wrap the function to give it LangChain's invoke() interface.
# Pass the function itself, without (), so it runs later when invoked.
# Despite its name, RunnableLambda also wraps ordinary named functions.
step = RunnableLambda(clean_title_with_config)

# RunnableConfig is a TypedDict: this annotation describes a regular dict.
# It does not perform Pydantic-style runtime validation of arbitrary values.
run_config: RunnableConfig = {
    "tags": ["day-03", "practice"],
    "metadata": {"exercise": "runnable_config", "attempt": 1},
}
title = "  LangChain learning  "

print("=== Case 1: plain Python call ===")
print("Result:", clean_title(title))

print("----")
print("=== Case 2: Runnable with explicit config ===")
result = step.invoke(title, config=run_config)
# Result is str because our function returns str, not an AIMessage.
print("Result:", result)
print("Result type:", type(result).__name__)

print("----")
print("=== Case 3: Runnable without explicit config ===")
# LangChain supplies default execution configuration when none is passed.
print("Result:", step.invoke(title))

# Your task: change tags and metadata, then predict whether Result changes.
# Next, change title itself and compare the behavior. See README.md.

# Verified terminal output:
# === Case 1: plain Python call ===
# Result: LANGCHAIN LEARNING
# ----
# === Case 2: Runnable with explicit config ===
# Tags: ['day-03', 'practice']
# Metadata: {'exercise': 'runnable_config', 'attempt': 1}
# Result: LANGCHAIN LEARNING
# Result type: str
# ----
# === Case 3: Runnable without explicit config ===
# Tags: []
# Metadata: {}
# Result: LANGCHAIN LEARNING
