from typing import Annotated

def combine(a, b):
    return a + b

number: Annotated[int, combine] = 30

print(number)