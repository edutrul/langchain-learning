from collections.abc import Callable


def greet(name: str) -> str:
    return f"Hello {name}"


def get_function() -> Callable[[str], str]:
    return greet


my_function = get_function()

print(my_function) # <function greet at 0x105a4cca0>
print(type(my_function)) # <class 'function'>
print(my_function("Eduardo"))

print()
print(get_function() is greet)
print(get_function()("Eduardo"))