# Special methods have double underscores on both sides: "dunder" methods.
# Python calls them for operations such as initialization, repr() and ==.
# We write them by hand here to understand what @dataclass generated for us.
# No Pydantic, dataclass decorator or LLM is involved in this file.


class Book:
    def __init__(self, title: str, pages: int):
        # __init__ initializes an instance, like PHP's __construct.
        # self is the current instance, similar to $this in PHP.
        # Input: title (str), pages (int). Return: None (implicitly).
        # These annotations do not enforce types at runtime.
        print("Inside __init__: assigning title and pages")
        self.title = title
        self.pages = pages

    def __repr__(self) -> str:
        # repr(book) calls this method. It must return a string.
        # !r asks Python to use repr() for each value, including string quotes.
        return f"Book(title={self.title!r}, pages={self.pages!r})"

    def __eq__(self, other):
        # first == second uses this method to compare their field values.
        # other is the object on the right side of the comparison.
        # Return True/False for another Book, or NotImplemented otherwise.
        if type(other) is not type(self):
            # This is a special value, not an exception. Python can try the
            # other object's comparison. If neither handles ==, it falls
            # back to identity. It does not mean "raise NotImplementedError".
            return NotImplemented
        return self.title == other.title and self.pages == other.pages


print("=== 1. __init__: initialize an instance ===")
first = Book(title="Python Basics", pages=120)
print("Stored title:", first.title)
print("Stored pages:", first.pages)

print("----")
print("=== 2. __repr__: describe an instance ===")
print("repr(first):", repr(first))
# print() normally uses str(). With no custom __str__, Python falls back
# to __repr__, which is why print(first) shows the same description here.
print("print(first):", first)

print("----")
print("=== 3. __eq__: compare field values ===")
second = Book(title="Python Basics", pages=120)
different = Book(title="Python Basics", pages=121)
print("first == second:", first == second)        # True: equal field values.
print("first == different:", first == different)  # False: pages differ.
print("first is second:", first is second)        # False: separate objects.
print("first == a string:", first == "Python Basics")  # False, no crash.

# @dataclass in 03_dataclasses.py generates comparable methods for you.
# It does not add the diagnostic print inside __init__ used in this lesson.
# Your exercise: change different.pages to 120. Predict which result changes.
# Question: does == call __eq__, or does it check object identity like is?

# Verified terminal output:
# === 1. __init__: initialize an instance ===
# Inside __init__: assigning title and pages
# Stored title: Python Basics
# Stored pages: 120
# ----
# === 2. __repr__: describe an instance ===
# repr(first): Book(title='Python Basics', pages=120)
# print(first): Book(title='Python Basics', pages=120)
# ----
# === 3. __eq__: compare field values ===
# Inside __init__: assigning title and pages
# Inside __init__: assigning title and pages
# first == second: True
# first == different: False
# first is second: False
# first == a string: False
