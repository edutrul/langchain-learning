
"""
Objective: Understand Python's zip() function.

- Iterate over multiple collections.
- Pair elements by position.
- Understand strict mode.
"""


# CASE 1: Two lists

print("\n=== CASE 1: TWO LISTS ===")

names = ["Eduardo", "John"]
ages = [35, 25]

for name, age in zip(names, ages):
    print(name, age)


# CASE 2: Three lists

print("\n=== CASE 2: THREE LISTS ===")

countries = ["Peru", "USA"]

for name, age, country in zip(names, ages, countries):
    print(name, age, country)


# CASE 3: Different lengths
# Stops at the shortest collection.

print("\n=== CASE 3: DIFFERENT LENGTHS ===")

a = [1, 2, 3]
b = ["A", "B"]

for x, y in zip(a, b):
    print(x, y)


# CASE 4: Strict mode
# Raises ValueError when lengths differ.

print("\n=== CASE 4: STRICT MODE ===")

try:
    for x, y in zip(a, b, strict=True):
        print(x, y)
except ValueError as error:
    print("Error:", error)


# CASE 5: Convert zip into a list of tuples.

print("\n=== CASE 5: LIST OF TUPLES ===")

result = list(zip(names, ages))

print(result)
print(type(result))
print(type(result[0]))
