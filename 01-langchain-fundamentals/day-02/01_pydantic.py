# Pydantic is a Python library that validates data using declared rules.
# BaseModel: parent class that provides validation and serialization methods.
# Field: adds rules to a field. ValidationError: exception for invalid input.
from pydantic import BaseModel, Field, ValidationError


# BaseModel turns these field declarations into runtime validation rules.
class Book(BaseModel):
    title: str  # Required field containing a string.
    # ge = greater than or equal to: pages >= 1 (the boundary 1 is allowed).
    # Examples: 1 and 120 pass; 0 and -5 fail.
    # Field(ge=1) defines a rule, not a default. You must still supply pages.
    pages: int = Field(ge=1)


# This is a Python dict, not JSON text. A dict enforces none of our Book rules.
# In a plain LLM call, response is an AIMessage and response.content can be
# JSON text (str), if requested. json.loads(response.content) can parse that
# text into a dict, then Book.model_validate(the_dict) checks our field rules.
# Alternative: Book.model_validate_json(json_text) parses and validates directly.
# Pydantic is useful when code needs structured fields, not just displayed text.
# It validates our declared rules, not factual truth. See README.md diagrams.
book_data = {"title": "Python Basics", "pages": 120}

# Input: dict. Output: Book, if all required fields satisfy the rules.
book = Book.model_validate(book_data)
print("Validated object:", book)
print("Title:", book.title)
print("Pages:", book.pages)
print("As a dictionary:", book.model_dump())

# Invalid data raises ValidationError instead of returning a Book.
invalid_data = {"title": "Python Basics", "pages": -5}
try:
    Book.model_validate(invalid_data)
except ValidationError as error:
    print("Validation failed:")
    for detail in error.errors():
        print(f"{detail['loc'][0]}: {detail['msg']}")

# Your task: try pages=0, pages="120", and a missing title, one at a time.
# Predict whether each input succeeds before running it. See README.md.

# Verified terminal output for the original data above:
# Validated object: title='Python Basics' pages=120
# Title: Python Basics
# Pages: 120
# As a dictionary: {'title': 'Python Basics', 'pages': 120}
# Validation failed:
# pages: Input should be greater than or equal to 1
