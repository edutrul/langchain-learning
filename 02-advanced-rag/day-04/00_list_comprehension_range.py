"""Combine a range, a filter, and a calculation in one comprehension."""

# Take numbers 1 to 10, keep those greater than 7, then double them.
# Input: range of integers. Output: list[int].
results = [number * 2 for number in range(1, 11) if number > 7]

print("From 1 to 10, keep numbers > 7, then double them:", results)  # [16, 18, 20]

# What happens for each number:
# 1 to 7 -> fail the condition, so skip them.
# 8      -> 8 > 7 is True  -> 8 * 2 = 16.
# 9      -> 9 > 7 is True  -> 9 * 2 = 18.
# 10     -> 10 > 7 is True -> 10 * 2 = 20.
# The condition checks the original number, before multiplication.


print("From 1 to 10, build {} for each number > 2:", [{} for number in range(1, 11) if number > 2])
print("From 1 to 10, build a value dictionary for each number > 2:", [{'value': number} for number in range(1, 11) if number > 2])


print("casefold() applied to 'EXPOrT':", 'EXPOrT'.casefold())
