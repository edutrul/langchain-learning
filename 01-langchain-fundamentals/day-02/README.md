# Day 2 — Structured data, starting with Pydantic

## Current lesson: validate data before using it

Day 1 returned free-form answer text. Applications often need fields they can
use programmatically: for example, a book title and a positive page count.
A plain string provides no such field contract. Even a Python dictionary can
contain missing fields, wrong types or impossible values.

We first learn validation with a small fixed dictionary. This script calls no
LLM. Later, the same idea will define the output we request from a chat model.
Only the first Day 2 exercise is implemented; the remaining roadmap topics
will be introduced after feedback. Day 1 topics not yet confirmed remain
unassessed even though you requested starting Day 2.

## Native Python: the problem

Python accepts this dictionary without checking whether its values make sense:

```python
book_data = {"title": "Python Basics", "pages": -5}
```

You could validate manually:

```python
if "title" not in book_data or not isinstance(book_data["title"], str):
    raise ValueError("title must be a string")
if "pages" not in book_data or type(book_data["pages"]) is not int:
    raise ValueError("pages must be an integer")
if book_data["pages"] < 1:
    raise ValueError("pages must be at least 1")
```

That works, but every new field adds checks you must maintain. These manual
checks illustrate the problem; they are not a reimplementation of all Pydantic
behavior. In particular, their type checks are stricter than Pydantic defaults.
Python type annotations alone do not enforce dictionary contents at runtime.

## What is Pydantic?

Pydantic is a Python library that validates data using rules declared in a
class. Think of it as a DTO (data transfer object) with built-in validation:
it checks incoming values before returning an object your application can use.
A regular dictionary does not enforce our positive-page-count rule on its own.

## Pydantic: declare the rules once

```python
class Book(BaseModel):
    title: str
    pages: int = Field(ge=1)
```

`BaseModel` is Pydantic's base class for validated data objects. `Book` inherits
its validation and serialization methods, much like a DTO with validation.
This small class is the data contract, not application scaffolding.

- `title: str` declares a required string field.
- `pages: int` declares a required integer field.
- `Field(ge=1)` adds a numeric constraint: greater than or equal to one.
  It does not provide a default page count; `pages` is still required.

### What does `ge=1` mean?

`ge` stands for **greater than or equal to**. `Field(ge=1)` means that the
validated page count must satisfy `pages >= 1`. The boundary is included:

| Page count | Comparison | Result |
| --- | --- | --- |
| `-5` | `-5 >= 1` is false | Rejected |
| `0` | `0 >= 1` is false | Rejected |
| `1` | `1 >= 1` is true | Accepted |
| `120` | `120 >= 1` is true | Accepted |

Read the full declaration as: "pages is a required integer whose value must
be at least one." The `1` is a minimum, not a default value. Leaving out
`pages` still causes a validation error.

### What happens during validation?

Pydantic builds a validation schema from these declarations. When
`Book.model_validate(book_data)` runs, it checks required fields, validates
or converts their values, and enforces the constraint. On success it returns
a `Book` instance. On failure it raises `ValidationError`; no validated object
is returned from that call. Our `try`/`except` catches that error so the script
can explain the failure rather than terminate with an uncaught exception.

```text
book_data (dict)
    -> Book.model_validate(...)
        -> valid   -> Book instance -> access book.title / book.pages
        -> invalid -> ValidationError -> explain the failed rule
```

| Expression | Input | Output |
| --- | --- | --- |
| `Book.model_validate(book_data)` | Dictionary | `Book`, or raises `ValidationError` |
| `book.title` | Validated object | `str` |
| `book.pages` | Validated object | `int` |
| `book.model_dump()` | Validated object | Python `dict` |
| `error.errors()` | Caught validation error | List of error-detail dictionaries |

`model_dump()` returns a dictionary, not a JSON string. A Pydantic model here
is a data class/schema, not a language model such as Gemma. Validation checks
the declared structure and constraints; it does not verify factual truth.
A made-up book with a positive page count could still satisfy this schema.

## Default conversion behavior

Pydantic may convert compatible values by default: a numeric string such as
`"120"` can become the integer `120`. A successful validation therefore does
not always mean the original input had exactly the declared Python types.
Strict validation is available when conversion is undesirable, but we will
keep this first example on the defaults. Explore the cases below yourself.

## Run

Pydantic 2.14.4 is already installed through LangChain and is now also declared
as a direct dependency because our code imports it. No new package installation,
Ollama server, API key or cloud service is needed for this exercise.

From the repository root:

```bash
source .venv/bin/activate
python 01-langchain-fundamentals/day-02/01_pydantic.py
```

## Your independent exercise

Change only `invalid_data`, one case at a time. Predict what happens, then run:

1. Set `pages` to `0`.
2. Set `pages` to the string `"120"`.
3. Remove the `title` field completely.

For each case, note whether validation returns an object or raises an error,
and which rule explains the result. The failure message is printed only inside
`except`, so a successful call in the final block will produce no extra output.
You can add `print("Accepted")` immediately after that validation call to make
success visible. Leave your observations in a comment in the script.

## Understanding check

1. What does a plain dictionary allow that our `Book` class rejects?
2. Is the result of `Book.model_validate(...)` a dictionary or a `Book` object?
3. If data passes validation, does that prove its contents are factually true?

Stop after this exercise and share your observations. Structured model output,
JSON Schema and parallel/conditional pipelines come later in Day 2.

## Official references

- [Pydantic models](https://docs.pydantic.dev/latest/concepts/models/)
- [Pydantic strict mode and default conversion](https://docs.pydantic.dev/latest/concepts/strict_mode/)
