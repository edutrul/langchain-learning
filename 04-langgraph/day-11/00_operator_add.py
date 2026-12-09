import operator

print(5 + 3)
print(operator.add(5, 3))

print(operator.add("Hello ", "Eduardo"))
# "Hello Eduardo"

print(operator.add([1, 2], [3, 4]))
# [1, 2, 3, 4]

print([1, 2] + [3, 4])

print("Hello " + "Eduardo")