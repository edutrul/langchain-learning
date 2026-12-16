# List
numbers = [10, 20, 30]

numbers[0] = 100
numbers.append(40)
print(numbers)

# Tuple
numbers = (10, 20, 30)
#numbers[0] = 100  # ❌ TypeError
#numbers.append(40)  # ❌ AttributeError
print(numbers[0])
for number in numbers:
    print(number)


a = (10)
b = (10,)

print(type(a))
print(type(b))