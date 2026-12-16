from collections.abc import Callable


def double(number: int) -> int:
    return number * 2

# func is the key
# Callable is the class
# [[int]] means the first argument whereas ,int the return statement.
def execute(func: Callable[[int], int], value: int) -> int:
    return func(value)

# NOW let's take a look at this...:

def add(a: int, b: int) -> int:
    return a + b

# [int, int] means first param is int and second param is int , int means return should be int.
def executeV2(func: Callable[[int, int], int], value_a: int, value_b: int) -> int:
    return func(value_a, value_b)

# *args means any variables... and then we use (*args) for unpacking...
def executeV3(func: Callable[[int, int], int], *args: int) -> int:
    return func(*args)


print(execute(double, 5))
print(executeV2(add, 5, 7))
print(executeV3(add, 5, 7))

