
"""
Objective:
- Pair elements using zip().
- Copy and enrich dictionaries.
- Sort elements using lambda expressions.

Pure Python. No external dependencies.
"""

documents = [
    {"id": "imports", "content": "CSV upload errors"},
    {"id": "exports", "content": "Download CSV reports"},
    {"id": "passwords", "content": "Reset password"}
]

grades = [
    {"score": 0, "reason": "Discusses uploading"},
    {"score": 3, "reason": "Direct answer"},
    {"score": 0, "reason": "Unrelated topic"}
]


# CASE 1: ZIP
# Pair elements from two collections by position.

print("\n=== CASE 1: ZIP ===")

for document, grade in zip(documents, grades, strict=True):
    print(document["id"], grade["score"], grade["reason"])


# CASE 2: COPY AND ENRICH
# Create new dictionaries without modifying the originals.

print("\n=== CASE 2: COPY AND ENRICH ===")

scored = []

for document, grade in zip(documents, grades, strict=True):

    new_document = {
        **document,
        "relevance": grade["score"],
        "reason": grade["reason"]
    }

    scored.append(new_document)

for document in scored:
    print(document)


# CASE 3: SORTING
# Sort by relevance, highest first.

print("\n=== CASE 3: SORTING ===")

ranked = sorted(
    scored,
    key=lambda document: -document["relevance"]
)

for document in ranked:
    print(document["id"], document["relevance"])


# CASE 4: VERIFY ORIGINAL DATA
# The original documents remain unchanged.

print("\n=== CASE 4: ORIGINAL DOCUMENTS ===")

for document in documents:
    print(document)
