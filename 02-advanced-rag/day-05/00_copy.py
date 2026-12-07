
"""
Objective: Understand copying in Python.

- Assignment by reference.
- Shallow copy.
- Dictionary unpacking.
- Deep copy.
"""

import copy


# CASE 1: Assignment (NOT a copy)

print("\n=== CASE 1: ASSIGNMENT ===")

original = {"score": 10}
duplicate = original

duplicate["score"] = 20

print("Original:", original)
print("Duplicate:", duplicate)
print("Same object:", original is duplicate)


# CASE 2: Dictionary copy()

print("\n=== CASE 2: COPY ===")

original = {"score": 10}
duplicate = original.copy()

duplicate["score"] = 20

print("Original:", original)
print("Duplicate:", duplicate)
print("Same object:", original is duplicate)


# CASE 3: Dictionary unpacking (**)

print("\n=== CASE 3: UNPACKING ===")

original = {"score": 10}

duplicate = {
    **original,
    "score": 20,
    "reason": "Direct answer"
}

print("Original:", original)
print("Duplicate:", duplicate)


# CASE 4: Shallow copy with nested dictionaries

print("\n=== CASE 4: SHALLOW COPY ===")

original = {"metadata": {"score": 10}}
duplicate = original.copy()

duplicate["metadata"]["score"] = 20

print("Original:", original)
print("Duplicate:", duplicate)


# CASE 5: Deep copy

print("\n=== CASE 5: DEEP COPY ===")

original = {"metadata": {"score": 10}}
duplicate = copy.deepcopy(original)

duplicate["metadata"]["score"] = 20

print("Original:", original)
print("Duplicate:", duplicate)
