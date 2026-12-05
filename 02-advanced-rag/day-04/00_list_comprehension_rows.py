"""Build one new dictionary per row, then return the resulting list."""

# Your examples: same iteration and filter, different item being built.
print("From 1 to 10, build {} for each number > 2:", [{} for number in range(1, 11) if number > 2])
# Output: [{}, {}, {}, {}, {}, {}, {}, {}]
# Each passing number creates a separate empty dictionary.

print("From 1 to 10, build value dictionaries for numbers > 2:", [{"value": number} for number in range(1, 11) if number > 2])
# Output: [{'value': 3}, {'value': 4}, {'value': 5}, {'value': 6},
#          {'value': 7}, {'value': 8}, {'value': 9}, {'value': 10}]
# The first expression now builds a dictionary containing the current number.

matches = [
    {"id": "exports", "content": "Export reports as CSV.", "source": "exports.txt"},
    {"id": "passwords", "content": "Reset your password.", "source": "passwords.txt"},
]

# A row is a dictionary. Square brackets read a value using its key.
row = matches[0]
print("Input rows (already selected, no search in this script):", matches)
print("First row's content:", row["content"])


# Input: list[dict]. Output: a new list[dict].
def convert_rows(matches):
    # The first expression is now an entire dictionary spanning several lines.
    # Each iteration builds a NEW dictionary using the current row's values.
    # "content" becomes "page_content"; "source" goes inside "metadata".
    return [
        {
            "id": row["id"],
            "page_content": row["content"],
            "metadata": {"source": row["source"]}
        }
        for row in matches
    ]


# The exact same operation using a normal loop.
def convert_rows_with_loop(matches):
    converted = []
    for row in matches:
        new_item = {
            "id": row["id"],
            "page_content": row["content"],
            "metadata": {"source": row["source"]}
        }
        converted.append(new_item)
    return converted


results = convert_rows(matches)
print("Converted dictionaries:", len(results))
for item in results:
    print("Converted item:", item)

print("Same results:", results == convert_rows_with_loop(matches))  # True

# Connection to your retriever:
# [{...} for row in matches]         -> list of dictionaries.
# [Document(...) for row in matches] -> list of Document objects.
# The comprehension works the same way; only the item being built changes.
# "return" sends the completed list back to the caller of the function.
# The original matches list and its dictionaries are unchanged.
