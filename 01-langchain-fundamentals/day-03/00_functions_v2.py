from collections.abc import Callable

# [], None means no params and None will be returned it is like void function as nothing to return then None is used.
def outer() -> Callable[[], None]:

    def inner() -> None:
        print("Hello from inner")

    print("Hello from outer")

    return inner


my_function = outer()

print("Between functions")

my_function()

print()

name = None
print(name)
print(type(name))