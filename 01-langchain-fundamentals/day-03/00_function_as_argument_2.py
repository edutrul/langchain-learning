def text_strip(text: str) -> str:
    print("Inside strip_text: executing now")
    return text.strip()

def text_upper(text: str) -> str:
    print("Inside make_upper: executing now")
    return text.upper()

class PythonStep:

    def __init__(self, function):
        """Receive a function object and store it without executing it."""
        self.function = function  # No (): store the function, not its result.

    def invoke(self, text: str) -> str:
        """Call the stored function with text and return its result."""
        return self.function(text)  # Parentheses here execute the function.


python_step__strip = PythonStep(function=text_strip)
result_stripped = python_step__strip.invoke(text="    hey how are you?  ")
print(result_stripped)
python_step__upper = PythonStep(function=text_upper)
result_upper = python_step__upper.invoke(text=result_stripped)
print(result_upper)
