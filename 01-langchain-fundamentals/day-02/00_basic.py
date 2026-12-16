# dataclasses is part of Python's standard library: no pip installation needed.
from dataclasses import asdict, dataclass

@dataclass
class Book:
    title: str
    pages: int
    desc: str
    is_available: bool | None = True

book = Book(title="Python Basics", pages=120, desc="Python Basics Long Description", is_available=True)
print("Stored title:", book.title)
print("Stored pages:", book.pages)
print("Stored description:", book.desc)
print("This book is available." if book.is_available else "This books is NOT available.")

