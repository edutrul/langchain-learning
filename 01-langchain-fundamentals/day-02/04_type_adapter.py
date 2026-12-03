from dataclasses import dataclass
from typing import Annotated

from pydantic import Field, TypeAdapter, ValidationError


# This is a standard Python dataclass, not a BaseModel subclass.
# @dataclass generates an initializer and a readable object representation.
@dataclass
class Book:
    title: str
    # Annotated attaches validation metadata to the int type.
    # Field(ge=1) still means pages >= 1, including the boundary.
    pages: Annotated[int, Field(ge=1)]


# Composition: a separate adapter validates data using the Book declarations.
# Book (capital B) is the class/schema, not a book instance.
# TypeAdapter(Book) prepares a validator; it does not validate any input yet.
# validate_python() and validate_json() belong to book_adapter, not to Book.
# No validation methods are injected into Book and no subclass is created.
# This fits existing supported types, such as standard dataclasses, without
# requiring them to inherit from BaseModel. It does not support every arbitrary
# corporate class automatically: an ordinary class may need explicit mapping
# to a supported schema or custom Pydantic integration.
# Removing @dataclass here makes this ordinary class unsupported for automatic
# schema generation. Restore the decorator instead of bypassing field checks
# with arbitrary_types_allowed=True, which does not provide dict-to-Book validation.
# Composition is a design choice, not universally better than BaseModel.
# Construct the adapter once and reuse it, rather than rebuilding its schema per call.
book_adapter = TypeAdapter(Book)

print("=== Case 1: Python dictionary ===")
book_data = {"title": "Python Basics", "pages": 121}
book = book_adapter.validate_python(book_data)  # dict -> Book dataclass.
print("Accepted:", book)
print("Pages:", book.pages)

print("----")
print("=== Case 2: JSON text ===")
json_text = '{"title": "Python Basics", "pages": 121}'
book_from_json = book_adapter.validate_json(json_text)  # JSON str -> Book.
print("Accepted:", book_from_json)

print("----")
print("=== Case 3: your independent experiment ===")
trial_data = {"title": "Python Basics", "pages": 0}
print("Input:", trial_data)
try:
    trial_book = book_adapter.validate_python(trial_data)
    print("Accepted:", trial_book)
except ValidationError as error:
    print("Rejected (handled ValidationError):")
    for detail in error.errors():
        print(f"{detail['loc'][0]}: {detail['msg']}")

print("=== Finished normally ===")

# Important: calling Book(...) directly does NOT invoke the adapter.
# Standard dataclasses do not enforce these validation rules themselves.
# Validate incoming dictionaries/JSON through book_adapter at the boundary.
# This approach is an alternative, not automatically stronger than BaseModel.

# Verified output:
# === Case 1: Python dictionary ===
# Accepted: Book(title='Python Basics', pages=121)
# Pages: 121
# ----
# === Case 2: JSON text ===
# Accepted: Book(title='Python Basics', pages=121)
# ----
# === Case 3: your independent experiment ===
# Input: {'title': 'Python Basics', 'pages': 0}
# Rejected (handled ValidationError):
# pages: Input should be greater than or equal to 1
# === Finished normally ===
