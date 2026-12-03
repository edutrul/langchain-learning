# dataclasses is part of Python's standard library: no pip installation needed.
from dataclasses import asdict, dataclass


# Plain Python class: write the initializer yourself.
class PlainBook:
    def __init__(self, title: str, pages: int):
        # self refers to the current instance, similar to $this in PHP.
        self.title = title
        self.pages = pages


# A class decorator receives a class, processes it and returns a class.
# @dataclass is equivalent here to defining Book, then Book = dataclass(Book).
# Python calls the decorator when defining the class, not for each instance.
# "Dunder" means "double underscore", as in __init__, __repr__ and __eq__.
# @dataclass is a decorator: Python calls it when defining the class.
# It generates __init__, __repr__ and __eq__ with the default settings.
# This class does not inherit from Pydantic's BaseModel.
@dataclass
class Book:
    title: str
    pages: int


print("=== Case 1: plain class, handwritten initializer ===")
plain_book = PlainBook(title="Python Basics", pages=120)
print("Title:", plain_book.title)
print("Pages:", plain_book.pages)
print("book:", plain_book)  # No generated __repr__, so this is not readable.
# above code throws book: <__main__.PlainBook object at 0x102d5f380>.

print("----")
print("=== Case 2: dataclass, generated initializer and representation ===")
book = Book(title="Python Basics", pages=120)  # Returns a Book instance.
print("Book:", book)  # Generated __repr__ makes this readable.
print("As dictionary:", asdict(book))  # Book -> dict using a helper function.

print("----")
print("=== Case 3: generated equality compares field values ===")
other_book = Book(title="Python Basics", pages=120)
print("Equal values:", book == other_book)  # Generated __eq__ -> bool.
print("Same object:", book is other_book)   # Identity check -> bool.

print("----")
print("=== Case 4: a standard dataclass does not validate values ===")
unchecked_book = Book(title="Python Basics", pages=0)
print("Accepted without validation:", unchecked_book)
# pages: int is a type hint, not a positive-page-count rule or runtime check.
# Use the separate TypeAdapter example when incoming data needs validation.

# Your exercise: add author: str to Book, then update every Book(...) call.
# Observe how the new field appears in the generated representation and asdict.

# Verified terminal output:
# === Case 1: plain class, handwritten initializer ===
# Title: Python Basics
# Pages: 120
# ----
# === Case 2: dataclass, generated initializer and representation ===
# Book: Book(title='Python Basics', pages=120)
# As dictionary: {'title': 'Python Basics', 'pages': 120}
# ----
# === Case 3: generated equality compares field values ===
# Equal values: True
# Same object: False
# ----
# === Case 4: a standard dataclass does not validate values ===
# Accepted without validation: Book(title='Python Basics', pages=0)
