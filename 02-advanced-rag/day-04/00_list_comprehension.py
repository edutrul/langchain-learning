"""Basic list comprehensions: list[int] -> a new list[int]."""

# The first part decides what goes into the new list.
# The "for" part takes each value from the original list.
#
# [what_to_put_in_the_list for number in original_list]
#
# Here, the first "number" puts the current value into the new list.
copy = [number for number in [4, 6, 8, 9]]

print("Copy [4, 6, 8, 9]:", copy)  # [4, 6, 8, 9]

# Change the first part to change what goes into the new list:
doubled = [number * 2 for number in [1, 2, 3]]

print("Double each number in [1, 2, 3]:", doubled)  # [2, 4, 6]
# The first part can also be a fixed value: put 0 in the list each time.
# There are four original numbers, so the new list contains four zeros.
print("Build one zero per number in [4, 6, 8, 9]:", [0 for number in [4, 6, 8, 9]])
# Output: [0, 0, 0, 0]
