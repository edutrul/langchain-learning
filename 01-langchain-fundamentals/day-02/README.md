# Day 2 — Python foundations and structured data

## Learning order

The files and explanations now follow prerequisite order. Existing files were
renamed, not duplicated; their examples remain available.

| Order | File | Focus |
| --- | --- | --- |
| 1 | [01_special_methods.py](01_special_methods.py) | Handwritten initialization, representation and equality |
| 2 | [02_dataclasses.py](02_dataclasses.py) | Generate those methods with a decorator |
| 3 | [03_pydantic.py](03_pydantic.py) | Validate fields and constraints with BaseModel |
| 4 | [04_type_adapter.py](04_type_adapter.py) | Validate a standard dataclass using composition |

These scripts are independent. Run each from the repository root using
`.venv/bin/python 01-langchain-fundamentals/day-02/<filename>`.
No Ollama server or cloud API is needed. Follow one concept at a time and use
the exercises below to check your understanding. Renaming files does not mark
any lesson complete. The larger Field example remains pending your feedback.

## Python prerequisite: __init__, __repr__ and __eq__

Run the standalone explanation with handwritten implementations:

```bash
python 01-langchain-fundamentals/day-02/01_special_methods.py
```

**Dunder** is short for **double underscore** (`__`). Methods whose names
start and end with double underscores, such as `__init__`, `__repr__` and
`__eq__`, are called **dunder methods**, **special methods**, or **magic methods**.
They are Python-defined hooks that your class can implement to customize
object behavior. They are not all automatically supplied with your desired
behavior: in this file we write them ourselves; `@dataclass` generates the
selected methods according to its settings. Python connects them to familiar
operations. We implement them explicitly here so you can understand what the dataclass
decorator will generate in the next file.

| Operation | Method | Input | Return |
| --- | --- | --- | --- |
| `Book(title="Python Basics", pages=120)` | `__init__` initializes the newly created instance | Current instance (`self`), title, pages | `None` |
| `repr(book)` | `__repr__` describes the instance | Current instance (`self`) | `str` |
| `first == second` | `__eq__` compares field values in our implementation | Current instance and other object | `bool` or `NotImplemented` |

`__init__` is similar in purpose to PHP's `__construct`. Technically,
`__new__` creates the Python instance before `__init__` initializes it; you do
not need to implement `__new__` for this example. `self` means the current
instance, comparable to PHP's `$this`.

`__repr__` returns a readable developer representation. It does not print by
itself. The `!r` in an f-string uses a value's representation, so a string title
gets quotes. `print(book)` normally uses `str(book)`; because this class has no
custom `__str__`, Python uses its `__repr__` as the fallback.

`__eq__` defines how this class compares values using `==`. The example checks
that both objects have the same class and then compares title and pages.
`is` checks object identity instead and does not use `__eq__`.

For an unsupported comparison type, `__eq__` returns the special singleton
`NotImplemented`. Python can try the other object's equality implementation;
if neither supports equality, it falls back to identity. This is different
from raising the exception `NotImplementedError`.

```text
Book(...)       -> __init__ assigns fields
repr(book)      -> __repr__ returns a descriptive string
first == second -> __eq__ compares fields in our implementation
first is second -> identity check, independent of __eq__
```

The handwritten class does not validate page counts or runtime types. Neither
these methods nor the ordinary dataclass decorator automatically provides
Pydantic validation. Adding print statements inside `__init__` is just a
teaching aid to show when initialization happens.

Your task: in the new file, change `different.pages` from 121 to 120 and predict
which equality result changes. Why does `first is second` remain false?

### Docstrings, f-strings and !r

Documenting a method's purpose and return value is good practice when it helps
the reader understand its contract. In Python, the conventional method
documentation is a **docstring**: a triple-quoted string that is the first
statement inside the method. Comments above a method are useful for extra
context, but are not its docstring. IDE help and `help(Book.__repr__)` can show
the docstring. The source file now includes both contextual comments and
method docstrings.

```python
def __repr__(self) -> str:
    """Return a developer-friendly description of this Book."""
    return f"Book(title={self.title!r}, pages={self.pages!r})"
```

- `f` before the quotes creates a **formatted string literal** (f-string).
  Python evaluates expressions inside `{...}` and inserts formatted values.
- `self.title` reads the title from the instance being described.
- `!r` means apply `repr()` to that value before formatting. String
  representations show quotes and escaped characters, useful when debugging.
- `-> str` is the return type annotation. It does not convert the result.
- The result is an ordinary Python string describing a Book, not a new Book.

For `title = "Python Basics"`:

```python
f"Title: {title}"    # Title: Python Basics
f"Title: {title!r}"  # Title: 'Python Basics'
```

`__repr__` provides a developer representation; `__str__` provides the readable
string conversion closer to PHP's `__toString`. Our class has no `__str__`,
so its string conversion falls back to `__repr__`. That explains why
`print(book)` displays the representation in this example.

For `first == second` in our same-class example, `self` refers to `first`,
and `other` refers to `second`. They need not be the same instance: our method
compares their field values. `first is second` checks identity instead.
PHP also supports object comparison: `==` compares class and property values,
while `===` requires the same instance. Python's `__eq__` lets the class define
its own equality behavior; the operators are not otherwise interchangeable
across the two languages.

## Python prerequisite: what is a dataclass?

A dataclass is a Python class intended to hold data, with common methods
generated for you. It comes from the standard library, independently of
Pydantic or LangChain. A normal data class often needs repetitive initialization,
readable display and value-comparison code. `@dataclass` supplies those methods
from the declared fields.

Run the independent example you requested:

```bash
python 01-langchain-fundamentals/day-02/02_dataclasses.py
```

You can study this before `04_type_adapter.py`: it explains the plain Python
object that the adapter validates. These are learner-requested prerequisites,
not a new LangChain topic.

### Plain class versus dataclass

Without the decorator, you can write initialization yourself:

```python
class PlainBook:
    def __init__(self, title: str, pages: int):
        self.title = title
        self.pages = pages
```

`__init__` initializes the instance, similar in purpose to PHP's `__construct`.
`self` is the explicit current-instance parameter, comparable to `$this`.
With a dataclass, the field declarations supply that information:

```python
from dataclasses import dataclass

@dataclass
class Book:
    title: str
    pages: int

book = Book(title="Python Basics", pages=120)
```

Under the default settings, the decorator generates these methods when the
class is defined, unless a relevant method is already supplied:

| Method | Purpose | Example |
| --- | --- | --- |
| `__init__` | Assign constructor arguments to instance fields | `Book(title="Python Basics", pages=120)` |
| `__repr__` | Produce a readable developer representation | `Book(title='Python Basics', pages=120)` |
| `__eq__` | Compare field values between instances of the same class | `book == other_book` |

`==` compares values here, while `is` checks whether two references point to
the exact same object. Two separately constructed Books can be equal while
being different objects. `asdict(book)` is a separate standard-library helper
that converts a dataclass instance to a dictionary; it is not a Book method.

```text
Book class with annotated fields
    -> dataclass decorator runs at class definition
    -> methods are generated on the class
    -> Book(...) initializes an instance using generated __init__
```

### Is @dataclass a PHP annotation or attribute?

It looks similar because it appears above a class, but **it is a Python class
decorator**, not a PHP-style attribute or a docblock annotation. A decorator
is a callable Python invokes with the class. For this simple example,
`@dataclass` has the same effect as writing:

```python
class Book:
    title: str
    pages: int

Book = dataclass(Book)
```

A class decorator receives a class, processes it and returns a class.
Decorators can perform different tasks; generating these data-object methods
is specifically what `dataclass` does.
The decorator processes the class and returns the decorated class. There is
no `extends BaseModel` relationship here. With the defaults used in our example,
`dataclass` adds methods to the original class.

PHP attributes (`#[...]`) attach structured metadata that application/framework
code can inspect through reflection. They do not automatically run a decorator
that generates these data-class methods. Likewise, `title: str` is a Python
**type annotation**, distinct from the `@dataclass` decorator above the class.

A PHP class using constructor property promotion offers a familiar way to
reduce data-object initialization code:

```php
class Book {
    public function __construct(
        public string $title,
        public int $pages,
    ) {}
}
```

This comparison covers initialization only. PHP typed properties enforce types
at runtime under PHP's rules; ordinary Python dataclass hints do not. This PHP
class also does not automatically generate the same representation or equality
methods as a Python dataclass.

### Where does validation fit?

A standard `@dataclass` does not check field types or require a positive page
count at runtime. `Book(title="Python Basics", pages=0)` succeeds. To apply our
Pydantic rules, `04_type_adapter.py` adds `Annotated` constraint metadata and
validates incoming data through a `TypeAdapter`.

| Component | Responsibility |
| --- | --- |
| Standard `@dataclass` | Generate useful data-object methods |
| `Field(ge=1)` metadata | Describe the minimum-value rule for Pydantic |
| `TypeAdapter` | Read supported type/constraint declarations and validate incoming data |

Pydantic also has its own dataclass decorator with validation behavior. Our
examples explicitly import **the standard-library** `dataclasses.dataclass`.
Do not assume all similarly named decorators have the same behavior.

### Your dataclass exercise and questions

Add a required `author: str` field to the dataclass in `02_dataclasses.py`.
Supply that argument in every `Book(...)` call. Run it and observe the generated
representation and dictionary output. Leave `PlainBook` as the original comparison.

1. Which method lets you create `Book(title=..., pages=..., author=...)`?
2. Why can two Book instances satisfy `==` but not `is`?
3. Does `@dataclass` alone reject a page count of zero?

After your feedback, we will build the requested larger `Field` example,
with a list of the constraints used and clearly separated accepted/rejected
cases. It has not been implemented yet so we can focus on dataclasses first.

## Why learn this for an LLM application?

Day 1's `model.invoke(...)` still returns an `AIMessage`. Pydantic does not
replace that message. If we ask for JSON using a plain text prompt, the
message's `content` can contain JSON text. Our application then parses and
validates that content before using it as structured data.

For example, a prose answer such as "The book is Python Basics with 120 pages"
is useful to a reader. Code that needs a title and a page count benefits from
explicit fields instead of extracting them from arbitrary sentences.

Validation matters when downstream code depends on these fields: saving a
record, displaying a page count, or performing a calculation. A JSON parser
alone does not enforce that `title` exists or that `pages` is at least one.
Pydantic lets us declare those rules once and report violations consistently.
It is a general Python library, useful for API input and files too.

Pydantic is not mandatory for every LLM application. Displaying a plain text
answer does not require a `Book` schema. Manual validation or another library
can also enforce rules. The reason to learn it here is that LangChain can use
Pydantic classes for structured outputs, which we will connect later.

## Python dictionary versus JSON text

These values look similar but have different Python types:

```python
book_data = {"title": "Python Basics", "pages": 120}    # dict
json_text = '{"title": "Python Basics", "pages": 120}' # str containing JSON
```

The outer single quotes in the second line delimit a Python string. They are
not part of its JSON contents. JSON object keys use double quotes. A Python
dictionary is an in-memory data structure; JSON is a data interchange format.
JSON objects decode to dictionaries, but JSON can also represent arrays,
strings, numbers, booleans and null. We expect an object for this `Book`.

### The complete data path

This diagram assumes a plain `ChatOllama.invoke()` call and plain text content
containing a JSON object. The original Day 1 prompt requests prose, so its
answer cannot simply be parsed as book JSON. These diagrams explain the next
connection without adding another executable exercise yet.

```mermaid
flowchart TD
    message["response<br/>AIMessage"] -->|"read .content"| text["JSON text<br/>Python str"]
    text -->|"json.loads"| data["Parsed JSON object<br/>Python dict"]
    text -->|"malformed JSON"| parseError["JSONDecodeError"]
    data -->|"Book.model_validate"| rules{"Required fields, types<br/>and pages >= 1?"}
    rules -->|"Pass"| book["Validated Book object<br/>book.title and book.pages"]
    rules -->|"Fail"| validationError["ValidationError"]
    text -.->|"Book.model_validate_json<br/>parse and validate directly"| book
    text -.->|"Direct path: parsing or validation fails"| validationError
```

The dotted route is an alternative, not an additional step. The direct method
reports both malformed JSON and schema violations as `ValidationError`.
Successful validation checks the declared rules, not the truth of the answer.

### Concrete example without an LLM call

This snippet is self-contained. We construct an `AIMessage` manually to stand
in for a model response, so we can focus on types and validation without
calling Ollama. The generated text in a real call is not guaranteed to match
this valid example.

```python
import json
from langchain_core.messages import AIMessage
from pydantic import BaseModel, Field

class Book(BaseModel):
    title: str
    pages: int = Field(ge=1)

# A fixed example response, not the result of running an LLM.
response = AIMessage(content='{"title": "Python Basics", "pages": 120}')

book_data = json.loads(response.content)  # str -> dict for this JSON object.
book = Book.model_validate(book_data)    # dict -> Book, or ValidationError.
print(book.title)                        # Python Basics
print(book.pages)                        # 120

# Alternative: use this instead of the two parsing/validation lines above.
book_direct = Book.model_validate_json(response.content)  # JSON str -> Book.
print(book_direct == book)                               # True
```

`Book.model_validate(...)` is called on the class defining the rules, not on
the LLM client. `json.loads()` parses JSON syntax; Pydantic validates field
rules. The direct JSON method combines parsing and validation without needing
a separate `json.loads()` call. Conversion behavior can differ for some field
types or strict configurations, so these are two successful paths for this
simple string-and-integer example, not identical APIs in every situation.

### Sequence diagram: an actual model call followed by validation

The model call below is conceptual: a future prompt must request a book JSON
object. The transport between the adapter and local model is abbreviated.
The successful parsing path is shown; malformed JSON stops at the parser.

```mermaid
sequenceDiagram
    participant App as Your Python code
    participant Chat as ChatOllama
    participant LLM as Ollama and local model
    participant Parser as Python json module
    participant Validator as Book via Pydantic

    App->>Chat: invoke(prompt requesting book JSON)
    Chat->>LLM: Send prompt and generation options
    LLM-->>Chat: Generated assistant content
    Chat-->>App: response (AIMessage)
    Note over App: response.content is a str in this example
    App->>Parser: json.loads(response.content)
    Parser-->>App: book_data (dict for a JSON object)
    App->>Validator: Book.model_validate(book_data)
    alt Required fields and values satisfy the rules
        Validator-->>App: book (Book instance)
        Note over App: Use book.title and book.pages
    else A declared rule fails
        Validator-->>App: Raise ValidationError
        Note over App: Handle the error before using the data
    end
```

### Parsing, validation and truth are separate checks

| Input content | JSON parsing | Book validation |
| --- | --- | --- |
| `The book has 120 pages.` | Fails: not JSON | Not reached |
| `{"title": "Python Basics", "pages": -5}` | Succeeds | Fails: page count below 1 |
| `{"pages": 120}` | Succeeds | Fails: title missing |
| `{"title": "Invented Book", "pages": 120}` | Succeeds | Succeeds, but proves no factual truth |

Asking an LLM to "return JSON" alone guarantees neither valid JSON nor valid
field values. The `AIMessage` wrapper also does not enforce our `Book` rules.
It describes the assistant message, while `Book` describes our application data.
In a future lesson we will request schema-constrained model output and show
how LangChain coordinates these pieces.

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

### Other Field constraints beyond ge

See the [official field constraints guide](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints)
and the [full Field API reference](https://docs.pydantic.dev/latest/api/fields/#pydantic.fields.Field).
Constraints apply to compatible field types: numeric comparisons for numbers,
length constraints for strings/collections, and patterns for strings.

| Rule | Meaning | Example | Accepted | Rejected |
| --- | --- | --- | --- | --- |
| `gt` | Greater than, excluding the boundary | `Field(gt=0)` | `1` | `0` |
| `ge` | Greater than or equal to | `Field(ge=1)` | `1` | `0` |
| `lt` | Less than, excluding the boundary | `Field(lt=100)` | `99` | `100` |
| `le` | Less than or equal to | `Field(le=100)` | `100` | `101` |
| `multiple_of` | Must be a multiple of this number | `Field(multiple_of=5)` | `10` | `12` |
| `min_length` | Minimum number of characters/items | `Field(min_length=3)` | `"Book"` | `"Hi"` |
| `max_length` | Maximum number of characters/items | `Field(max_length=5)` | `"Book"` | `"Python"` |
| `pattern` | String must match a regular expression | `Field(pattern=r"^BOOK-[0-9]+$")` | `"BOOK-123"` | `"ABC-123"` |

You can combine constraints. These are alternative field declarations to
explore, not changes applied to our existing Book class:

```python
title: str = Field(min_length=1, max_length=100)  # Between 1 and 100 characters.
pages: int = Field(ge=1, le=1000)                # Between 1 and 1000 inclusive.
```

With the combined page rule, 121 still passes, but 1001 fails. The current
script uses only `ge=1`, so it still has no maximum. A title consisting of
spaces can satisfy a minimum length; length alone does not enforce meaningful
content. The regex example uses anchors to describe the whole identifier.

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
python 01-langchain-fundamentals/day-02/03_pydantic.py
```

## Why did 121 appear to fail?

`121 >= 1` is true, so `pages=121` passes our rule. There is no upper bound.
The script makes two independent validation calls:

- **Case 1: baseline** validates `book_data`, initially with `pages=120`.
- **Case 2: your experiment** validates `trial_data`, initially with `pages=-5`.
  This dictionary was originally named `invalid_data`. It is renamed because
  your experiments can make it valid too.

Changing the page count in Case 1 does not change Case 2. If Case 1 uses 121
while Case 2 still uses -5, the first succeeds and the second is rejected.
Separators and input labels now make the source of each result visible.

To check 121 yourself, edit only this line in Case 2:

```python
trial_data = {"title": "Python Basics", "pages": 121}
```

You should see `Accepted: title='Python Basics' pages=121` for that case.
The `try`/`except ValidationError` catches rejected inputs in Case 2, prints
the details, and lets execution reach `=== Finished normally ===`.
A handled validation error is different from an uncaught exception traceback.
Case 1's fixed baseline is outside the handler; keep it valid while experimenting
in Case 2. Other exceptions, such as a syntax error, are not caught by this
validation handler.

## Your independent exercise

Change only `trial_data` in Case 2, one case at a time. Predict what happens, then run:

1. Set `pages` to `0`.
2. Set `pages` to the string `"120"`.
3. Remove the `title` field completely.

For each case, note whether validation returns an object or raises an error,
and which rule explains the result. Case 2 prints `Accepted` on success or
`Rejected (handled ValidationError)` on failure. Leave your observations in a
comment in the script.

## Understanding check

1. What does a plain dictionary allow that our `Book` class rejects?
2. Is the result of `Book.model_validate(...)` a dictionary or a `Book` object?
3. If data passes validation, does that prove its contents are factually true?

Stop after this exercise and share your observations. Structured model output,
JSON Schema and parallel/conditional pipelines come later in Day 2.

## Additional comparison: TypeAdapter and composition

Run the separate, independent example you requested:

```bash
python 01-langchain-fundamentals/day-02/04_type_adapter.py
```

It defines the same book fields with a **standard Python dataclass**, then
passes that type to a separate Pydantic `TypeAdapter`. The dataclass does not
inherit from `BaseModel`. This demonstrates composition: one object validates
data for another type rather than putting Pydantic behavior on the data class.
It is not an LLM call, and needs no new dependencies.

```python
from dataclasses import dataclass
from typing import Annotated
from pydantic import Field, TypeAdapter

@dataclass
class Book:
    title: str
    pages: Annotated[int, Field(ge=1)]

book_adapter = TypeAdapter(Book)
book = book_adapter.validate_python({"title": "Python Basics", "pages": 121})
```

`@dataclass` is a standard Python decorator that generates methods such as
`__init__` for holding data. `Annotated[int, Field(ge=1)]` means an integer
with extra metadata describing the minimum. Pydantic reads that metadata
when constructing the adapter's validator. Creating `TypeAdapter(Book)`
does not validate any data yet; `validate_python()` or `validate_json()` does.
Construct the adapter once and reuse it so its schema is not rebuilt for every
request.

| Need | BaseModel approach | TypeAdapter + dataclass approach |
| --- | --- | --- |
| Declare data | `class Book(BaseModel)` | `@dataclass class Book` |
| Validate dictionary | `Book.model_validate(data)` | `book_adapter.validate_python(data)` |
| Validate JSON text | `Book.model_validate_json(text)` | `book_adapter.validate_json(text)` |
| Result in these examples | `Book` BaseModel instance | `Book` dataclass instance |
| Access page count | `book.pages` | `book.pages` |
| Validation when calling `Book(...)` directly | Yes, normal BaseModel initialization | No, ordinary dataclass initialization |

### Why this is composition, and where the methods belong

```python
book_adapter = TypeAdapter(Book)          # Book is the class, not an instance.
book = book_adapter.validate_python(data) # Adapter method returns a Book.
```

The validation behavior belongs to `book_adapter`. `Book` describes the data.
Creating the adapter does not inject `validate_python()` into Book or create
a subclass. We combine a data type and a separate validator instead of making
the data class inherit its validation behavior from `BaseModel`.

```text
Book                         -> supported data type with fields and constraints
book_adapter                 -> separate TypeAdapter configured for Book
book_adapter.validate_python -> validates input, then returns a Book instance
```

This can fit an existing corporate codebase: keep a supported domain data type
and use the adapter where external data enters the application. There is no
need to extend that type's inheritance hierarchy. However, the input type must
be supported, and the constraints must actually be declared. For example, an
existing dataclass with only `pages: int` has no positive-page constraint until
you supply an appropriate declaration or validation schema.

For an arbitrary ordinary class, automatic adaptation is not guaranteed. You
may need an explicit mapping from validated data into your existing class, or
a custom Pydantic integration. Do not assume inheritance-free validation means
any existing object can be passed as a schema unchanged.

### Why removing @dataclass failed in our experiment

The decorator makes this class a standard dataclass with a field structure
Pydantic recognizes. Without it, `class Book` is an ordinary class with type
annotations. `TypeAdapter(Book)` then fails to generate a schema automatically
and raises `PydanticSchemaGenerationError` before any input is validated.

The earlier `AttributeError` for `__pydantic_core_schema__` in the traceback is
an internal lookup failure Pydantic handles before trying schema generation.
The final schema-generation error explains why the adapter cannot be prepared.

Restoring `@dataclass` is the appropriate fix for this example. Enabling
`arbitrary_types_allowed=True` does not supply dictionary-to-Book field
validation; it is not a substitute for a supported schema.

Composition fits this separation of responsibilities. BaseModel inheritance
fits defining a new validated data object. Choose according to your data types
and application boundaries, rather than treating either as universally better.

### Which is the better choice?

For our upcoming LangChain structured-output lesson, **keep BaseModel as the
default**: it provides a named schema, runtime validation and serialization
on the data object, and is directly supported in LangChain's structured-output
APIs. Its inheritance mechanism is intentional, not merely a workaround for
sharing helper methods.

Use **TypeAdapter** when you already have an existing type you want to keep,
or need validation for types such as dataclasses, TypedDicts, lists or unions
without creating a BaseModel subclass just for that purpose. The adapter is
a validator, not itself a schema class to pass indiscriminately to LangChain.
Check the specific integration's accepted schema types when connecting it.

Neither choice is automatically more robust or universally "best." Both are
current, documented Pydantic APIs. Official documentation establishes supported
use cases, not which approach has the largest market share. We have no basis
to claim TypeAdapter has replaced BaseModel as an industry standard.
Robustness depends on declared constraints, correct use at input boundaries,
and error handling, rather than avoiding inheritance alone.

### Important validation boundary

This standard dataclass can be constructed without Pydantic:

```python
book = Book(title="Python Basics", pages=0)
# Ordinary dataclass construction accepts this. No adapter was called.
```

Consequently, incoming data must go through `book_adapter` to enforce our
rules. The adapter path accepts 121 and rejects 0, just like the BaseModel
validation path. Default conversions still apply, and neither verifies facts
or automatically revalidates later attribute assignments.

```mermaid
flowchart TB
    data["Incoming dictionary or JSON text"]
    data --> base["Book BaseModel<br/>model_validate / model_validate_json"]
    data --> adapter["TypeAdapter for Book dataclass<br/>validate_python / validate_json"]
    base --> model["Validated BaseModel instance"]
    adapter --> dc["Validated standard dataclass instance"]
    base -.-> error["Invalid input: ValidationError"]
    adapter -.-> error
```

These are alternative designs, not two validation stages to run together.

### Your comparison exercise

In Case 3 of `04_type_adapter.py`, change only `trial_data` to try a positive
page count and then a missing title. Observe the returned object or handled
error. Keep the original `03_pydantic.py` for comparison.

1. Does `Book` in this file inherit from `BaseModel`?
2. Which object performs validation in this version?
3. Why does constructing the standard dataclass directly bypass the rules?

## Official references

- [Pydantic models](https://docs.pydantic.dev/latest/concepts/models/)
- [Pydantic strict mode and default conversion](https://docs.pydantic.dev/latest/concepts/strict_mode/)

- [Python JSON parsing](https://docs.python.org/3.14/library/json.html)
- [Pydantic JSON validation](https://docs.pydantic.dev/latest/concepts/json/)

- [Pydantic TypeAdapter](https://docs.pydantic.dev/latest/concepts/type_adapter/)
- [Pydantic performance: reuse adapters](https://docs.pydantic.dev/latest/concepts/performance/)
- [LangChain structured output](https://docs.langchain.com/oss/python/langchain/structured-output)

- [Python dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [PHP attributes](https://www.php.net/manual/en/language.attributes.overview.php)

- [Python special method names](https://docs.python.org/3.14/reference/datamodel.html#special-method-names)

- [Python f-strings and representation conversion](https://docs.python.org/3.14/tutorial/inputoutput.html#formatted-string-literals)
- [PHP object comparison](https://www.php.net/manual/en/language.oop5.object-comparison.php)
- [PHP __toString](https://www.php.net/manual/en/language.oop5.magic.php#object.tostring)
