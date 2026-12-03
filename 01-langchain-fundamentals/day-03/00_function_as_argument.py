"""Purpose: understand passing a function to a wrapper, without LangChain.

Read this before RunnableLambda(clean_title_with_config).
A function is a Python object: you can store it and pass it as an argument.
The wrapper below stores that function and calls it later, when invoke runs.
"""


def clean_title(text: str) -> str:
    """Return the input with surrounding whitespace removed and uppercased."""
    print("Inside clean_title: executing now")
    return text.strip().upper()


class PythonStep:
    """A tiny teaching wrapper that stores a function and invokes it later.

    This is not LangChain's implementation. It only demonstrates the
    function-passing pattern, without config, callbacks, retries or async.
    """

    def __init__(self, function):
        """Receive a function object and store it without executing it."""
        self.function = function  # No (): store the function, not its result.

    def invoke(self, text: str) -> str:
        """Call the stored function with text and return its result."""
        return self.function(text)  # Parentheses here execute the function.


print("=== Case 1: store a function in a variable ===")
saved_function = clean_title  # No (): this does not execute clean_title.
print("Function stored. No execution yet.")
result = saved_function("  python practice  ")  # Now it executes.
print("Result:", result)

print("----")
print("=== Case 2: pass the function to a wrapper ===")
step = PythonStep(clean_title)  # Pass the function itself as an argument.
print("Wrapper created. No execution yet.")
result = step.invoke("  python practice  ")  # Wrapper calls clean_title.
print("Result:", result)

# Compare the shapes:
# PythonStep(clean_title)               -> this tiny Python example.
# RunnableLambda(clean_title_with_config) -> LangChain wraps your function.
# clean_title is the FUNCTION. clean_title("hello") is a CALL returning str.
# PythonStep(clean_title("hello")) would execute immediately and store a str.
# Then invoke() would try to call that string and raise TypeError.

# Your exercise: define add_exclamation(text), which returns text + "!".
# Pass it to a new PythonStep, invoke it with "hello", and print the result.
# Predict: when does add_exclamation run, at wrapper creation or at invoke?

# Verified terminal output:
# === Case 1: store a function in a variable ===
# Function stored. No execution yet.
# Inside clean_title: executing now
# Result: PYTHON PRACTICE
# ----
# === Case 2: pass the function to a wrapper ===
# Wrapper created. No execution yet.
# Inside clean_title: executing now
# Result: PYTHON PRACTICE
