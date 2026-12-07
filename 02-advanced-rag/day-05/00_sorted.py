
"""
Objective: Understand sorted() and custom sorting keys.

- Ascending and descending order.
- Traditional functions as sorting keys.
- Lambda functions as sorting keys.
- Sorting with multiple criteria.
"""


# CASE 1: Ascending order

print("\n=== CASE 1: ASCENDING ===")

numbers = [5, 2, 8, 1]

print(sorted(numbers))


# CASE 2: Descending order

print("\n=== CASE 2: DESCENDING ===")

print(sorted(numbers, reverse=True))


# CASE 3: Sorting dictionaries with a traditional function

print("\n=== CASE 3: TRADITIONAL FUNCTION ===")

documents = [
    {"id": "imports", "score": 0},
    {"id": "exports", "score": 3},
    {"id": "passwords", "score": 1}
]


def get_score(document):
    print("Evaluating:", document)
    return document["score"]


ranked = sorted(documents, key=get_score)

print(ranked)


# CASE 4: Sorting dictionaries with lambda
# Equivalent to CASE 3.

print("\n=== CASE 4: LAMBDA FUNCTION ===")

ranked = sorted(
    documents,
    key=lambda document: document["score"]
)

print(ranked)


# CASE 5: Descending with reverse=True

print("\n=== CASE 5: REVERSE ===")

ranked = sorted(
    documents,
    key=get_score,
    reverse=True
)

print(ranked)


# CASE 6: Descending with a traditional function
# Negative values reverse the numerical sorting order.

print("\n=== CASE 6: NEGATIVE SCORE ===")


def get_negative_score(document):
    return -document["score"]


ranked = sorted(
    documents,
    key=get_negative_score
)

print(ranked)


# CASE 7: Descending with lambda
# Equivalent to CASE 6.

print("\n=== CASE 7: NEGATIVE SCORE WITH LAMBDA ===")

ranked = sorted(
    documents,
    key=lambda document: -document["score"]
)

print(ranked)


# CASE 8: Multiple criteria with a traditional function
# First: score descending.
# Second: ID alphabetically when scores are equal.

print("\n=== CASE 8: MULTIPLE CRITERIA ===")

documents = [
    {"id": "C", "score": 3},
    {"id": "B", "score": 1},
    {"id": "A", "score": 3}
]


def get_sorting_criteria(document):
    score = -document["score"]
    document_id = document["id"]

    return (score, document_id)


ranked = sorted(
    documents,
    key=get_sorting_criteria
)

print(ranked)


# CASE 9: Multiple criteria with lambda
# Equivalent to CASE 8.
# This is the approach used in our RAG reranker.

print("\n=== CASE 9: MULTIPLE CRITERIA WITH LAMBDA ===")

ranked = sorted(
    documents,
    key=lambda document: (
        -document["score"],
        document["id"]
    )
)

print(ranked)


# CASE 10: Verify original collection
# sorted() creates a new list.

print("\n=== CASE 10: ORIGINAL ===")

print("Original:", documents)
print("Ranked:", ranked)
print("Same object:", documents is ranked)
