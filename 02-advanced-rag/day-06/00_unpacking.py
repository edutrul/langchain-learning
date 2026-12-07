
"""
Objective: Understand iterable unpacking using *.
"""


# CASE 1: Without unpacking

numbers = [2, 3]

result = [1, numbers]

print(result)

# Output: [1, [2, 3]]


# CASE 2: With unpacking

result = [1, *numbers]

print(result)

# Output: [1, 2, 3]


# CASE 3: Unpacking multiple lists

a = [1, 2]
b = [3, 4]

result = [*a, *b]

print(result)

# Output: [1, 2, 3, 4]


# CASE 4: Unpacking a generator expression

numbers = [1, 2, 3]

result = [0, *(number * 2 for number in numbers)]

print(result)

# Output: [0, 2, 4, 6]


# CASE 5: Our Multi-Query example

question = "Where can I download reports?"

queries = [
    "  Report download location  ",
    "  CSV export location  "
]

candidates = [
    question,
    *(query.strip() for query in queries)
]

print(candidates)

# Output:
# [
#     "Where can I download reports?",
#     "Report download location",
#     "CSV export location"
# ]
