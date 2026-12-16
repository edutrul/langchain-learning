def add(*args): # it is a convention to call args and *args convert this as a tuple.
    return sum(args)

def addV2(*numbers): # we can call it *numbers
    return sum(numbers)

def addV3(*args: int) -> int: # each args must be integer
    return sum(args)


print(add(1, 2, 3))
print(addV2(1, 2, 3))
print(addV3(1, 2, 3))

