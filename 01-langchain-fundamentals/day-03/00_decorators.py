from collections.abc import Callable


def greet(name: str) -> str:
    return f"Hello {name}"


def my_decorator(func: Callable[[str], str]) -> Callable[[str], str]:

    def wrapper(name: str) -> str:
        print("Before execution")

        result = func(name)

        print("After execution")

        return result

    return wrapper


decorated_greet = my_decorator(greet)

print(decorated_greet("Eduardo"))

print()
print(decorated_greet.__name__)
print(greet.__name__)