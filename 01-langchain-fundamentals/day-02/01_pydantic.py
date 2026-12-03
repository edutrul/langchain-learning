# Pydantic is a Python library that validates data using declared rules.
# BaseModel: parent class that provides validation and serialization methods.
# Field: adds rules to a field. ValidationError: exception for invalid input.
# More Field rules: gt (>), ge (>=), lt (<), le (<=), multiple_of,
# min_length / max_length (string or collection length), pattern (string regex).
# Official reference: https://docs.pydantic.dev/latest/concepts/fields/#field-constraints
# More examples and accepted/rejected values are in this lesson's README.
from pydantic import BaseModel, Field, ValidationError


# BaseModel turns these field declarations into runtime validation rules.
class Book(BaseModel):
    title: str  # Required field containing a string.
    # ge = greater than or equal to: pages >= 1 (the boundary 1 is allowed).
    # Examples: 1, 120 and 121 pass; 0 and -5 fail. There is no maximum.
    # Field(ge=1) defines a rule, not a default. You must still supply pages.
    pages: int = Field(ge=1)


# This is a Python dict, not JSON text. A dict enforces none of our Book rules.
# In a plain LLM call, response is an AIMessage and response.content can be
# JSON text (str), if requested. json.loads(response.content) can parse that
# text into a dict, then Book.model_validate(the_dict) checks our field rules.
# Alternative: Book.model_validate_json(json_text) parses and validates directly.
# Pydantic is useful when code needs structured fields, not just displayed text.
# It validates our declared rules, not factual truth. See README.md diagrams.
print("=== Case 1: baseline (pages=120) ===")
book_data = {"title": "Python Basics", "pages": 120}

# Input: dict. Output: Book, if all required fields satisfy the rules.
book = Book.model_validate(book_data)
print("Validated object:", book)
print("Title:", book.title)
print("Pages:", book.pages)
print("As a dictionary:", book.model_dump())
print("----")

# A separate call: changing book_data above does not change this dictionary.
# Edit trial_data to experiment. It can contain valid OR invalid data.
# The original name invalid_data described the initial -5 example only.
print("=== Case 2: your independent experiment ===")
trial_data = {"title": "Python Basics", "pages": -5}
print("Input:", trial_data)
try:
    trial_book = Book.model_validate(trial_data)
    print("Accepted:", trial_book)
except ValidationError as error:
    # This is a handled error: the script continues after this block.
    print("Rejected (handled ValidationError):")
    for detail in error.errors():
        print(f"{detail['loc'][0]}: {detail['msg']}")

# Your task: edit trial_data. Try 121, 0, "120", or a missing title.
# Case 1 is a fixed baseline, while Case 2 is your experiment.
# Predict whether each input succeeds before running it. See README.md.

# Verified terminal output for the original data above:
# === Case 1: baseline (pages=120) ===
# Validated object: title='Python Basics' pages=120
# Title: Python Basics
# Pages: 120
# As a dictionary: {'title': 'Python Basics', 'pages': 120}
# ----
# === Case 2: your independent experiment ===
# Input: {'title': 'Python Basics', 'pages': -5}
# Rejected (handled ValidationError):
# pages: Input should be greater than or equal to 1

print("=== Finished normally ===")
# === Finished normally ===
