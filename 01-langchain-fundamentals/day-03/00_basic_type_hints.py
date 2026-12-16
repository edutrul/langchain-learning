name: str = "Eduardo"

age: int = 35

prices: list[int] = [10, 20, 30]


print(prices)
print(type(prices))

person: tuple[str, int, float, bool] = ("Eduardo", 35, 550.50, True)

print(person)

# Can be executed but NOT good practice and if used Pyright or mypy can detect these issues.
just_numbers: tuple[int, ...] = (2, 4, 5, -10, 0)
print(just_numbers)

numbers: tuple[int, ...] = (1, 5, 9, "df")

print(numbers)

class Book:
    pass

book = Book()

print(Book) # <class '__main__.Book'> class name
# same as writing...:
print(type(book)) # <class '__main__.Book'> Class name
print(type(Book)) # <class 'type'>
print(book) # The instance as it is <__main__.Book object at 0x10810e510>

