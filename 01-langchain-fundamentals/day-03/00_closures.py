from collections.abc import Callable


def outer(name: str) -> Callable[[], None]:

    def inner() -> None:
        print(f"Hello {name}")

    return inner


my_function = outer("Eduardo")
my_function()

greet_eduardo = outer("Eduardo")
greet_axel = outer("Axel")

greet_eduardo()
greet_axel()
greet_eduardo()

print()

print(greet_eduardo.__closure__)
print(greet_eduardo.__closure__[0].cell_contents)
print(greet_axel.__closure__[0].cell_contents)