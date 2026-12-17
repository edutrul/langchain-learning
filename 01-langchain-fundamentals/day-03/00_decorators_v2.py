from collections.abc import Callable


def my_decorator(func: Callable[[str], str]) -> Callable[[str], str]:

    print("Creating decorator")

    def wrapper(name: str) -> str:
        print("Before execution")
        result = func(name)
        print("After execution")

        return result

    return wrapper


@my_decorator
def greet(name: str) -> str:
    print("Executing original function")
    return f"Hello {name}"


print("Starting program")

print(greet("Eduardo"))
