def show_user(**kwargs):
    print (type(kwargs)) # <class 'dict'>
    for key, value in kwargs.items():
        print(f"{key} = {value}")


show_user(
    name="Eduardo",
    country="Peru",
    age=35,
)


print( (5,) )

numbers = (4, 5, 6)
for number in numbers:
    print(number)

for key, number in enumerate(numbers):
    print(number)

numbers = {
    "a": 4,
    "b": 5,
    "c": 6,
}
for key, number in numbers.items():
    print(key, number)