from collections.abc import Callable


def multiplier(factor: int) -> Callable[[int], int]:

    def multiply(number: int) -> int:
        return number * factor

    return multiply


double = multiplier(2)
triple = multiplier(3)

print(double(10))
print(triple(10))
print(double(5))

print(double is triple)