from collections.abc import Callable


def add(numbers: list[int]) -> int:
    return sum(numbers)


def execute(func: Callable[[list[int]], int], numbers: list[int]) -> int:
    return func(numbers)


print(execute(add, [10, 20, 30]))