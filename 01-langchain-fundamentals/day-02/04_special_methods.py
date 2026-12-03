# "Dunder" is short for "double underscore": __.
# Names such as __init__, __repr__ and __eq__ have double underscores on
# both sides, so they are called dunder methods (also called magic methods).
# These are Python-defined hooks you implement to customize object behavior.
# Python calls them for operations such as initialization, repr() and ==.
# We write them by hand here to understand what @dataclass generated for us.
# No Pydantic, dataclass decorator or LLM is involved in this file.


class Book:
    def __init__(self, title: str, pages: int):
        """Initialize this Book's fields from the supplied title and page count.

        Similar in purpose to PHP's __construct. Python creates the instance
        before calling this initializer. It returns None implicitly.
        """
        # __init__ initializes an instance, like PHP's __construct.
        # self is the current instance, similar to $this in PHP.
        # Input: title (str), pages (int). Return: None (implicitly).
        # These annotations do not enforce types at runtime.
        print("Inside __init__: assigning title and pages")
        self.title = title
        self.pages = pages

    # Developer representation: repr(book) calls __repr__.
    # Python convention: put method documentation in a docstring INSIDE it.
    def __repr__(self) -> str:
        """Return a developer-friendly description of this Book as a string.

        Input: self, the instance being described. Output: str, not a new Book.
        __repr__ is for debugging. __str__ is closer to PHP's __toString.
        Since this class has no __str__, str(book) falls back to __repr__.
        """
        # f before the quotes means formatted string (f-string).
        # Expressions inside {...} are evaluated and inserted into the string.
        # !r applies repr() to that expression before inserting it.
        # Example for title = "Python Basics":
        # f"{self.title}"   -> Python Basics (plain string formatting)
        # f"{self.title!r}" -> 'Python Basics' (representation includes quotes)
        # !r also makes escapes such as a newline visible as backslash-n.
        # For the integer 120, normal formatting and !r both display 120.
        # -> str above annotates the return type. It is not a conversion.
        return f"Book(title={self.title!r}, pages={self.pages!r})"

    def __eq__(self, other):
        """Compare title and pages with another Book of the same class.

        For first == second in this example, self refers to first and other
        refers to second. They can be different instances with equal values.
        Return bool for a supported comparison, otherwise NotImplemented.
        """
        # first == second uses this method to compare their field values.
        # other is the object on the right side of the comparison.
        # Return True/False for another Book, or NotImplemented otherwise.
        # type(object) returns its class: type(self) is Book in this example.
        # Read this as: "if these objects belong to different classes..."
        # We compare their CLASSES here, not whether they are the same instance.
        # This avoids reading .title or .pages from an unrelated object.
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
