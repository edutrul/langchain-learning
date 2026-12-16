def double(number):
    return number * 2


def triple(number):
    return number * 3


def execute(func, value):
    return func(value)


print(execute(double, 5))
print(execute(triple, 5))
print(execute(double(5), 5))