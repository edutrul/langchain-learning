def add(*args): # *args convert this as a tuple.
    total = 0
    # so we can iterate the tuple. or access with args[0], args[1]
    for number in args:
        total += number

    return total


print(add(10, 20))
print(add(10, 20, 30))
print(add(10, 20, 30, 40))