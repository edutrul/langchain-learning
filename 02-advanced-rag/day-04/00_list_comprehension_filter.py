"""One extra step: keep only numbers that pass a condition."""

numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

# The new part is "if number > 2": only keep numbers greater than 2.
# Input: list[int]. Output: a new list[int].
selected = [number for number in numbers if number > 2]

print("Input numbers:", numbers)
print("Keep numbers > 2:", selected)  # [3, 4, 5, 6, 7, 8, 9, 10]

# Read it in this order:
# 1. for number in numbers -> take each number.
# 2. if number > 2         -> check whether to keep it.
# 3. number               -> put that value into the new list.
# range(1, 11) gives numbers from 1 to 10: 1 included, 11 excluded.
# range is an iterable, not a list. list(range(1, 11)) creates the list.
# This is shorthand for writing out all ten numbers above.
print("Using range(1, 11), keep numbers > 2:", [number for number in range(1, 11) if number > 2])
# Output: [3, 4, 5, 6, 7, 8, 9, 10]
