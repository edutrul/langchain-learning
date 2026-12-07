"""Plain Python examples: special methods give familiar syntax its behavior.

Each example is independent. No LangChain or external packages are needed.
The comments show the expected output.
"""


# 1. __init__: initialize an object's attributes when creating it.
# Input: a name (str). Return: None; it stores the name on the object.
class Person:
    def __init__(self, name):
        self.name = name


person = Person("Eduardo")
print("__init__:", person.name)  # __init__: Eduardo


# 2. __add__: define what a + b does for our objects.
# Input: another Score. Output: int.
class Score:
    def __init__(self, points):
        self.points = points

    def __add__(self, other):
        return self.points + other.points


first_score = Score(10)
second_score = Score(20)
print("__add__:", first_score + second_score)  # __add__: 30
# Equivalent direct call: first_score.__add__(second_score)


# 3. __or__: define what a | b does for our objects.
# Input: another Word. Output: str.
class Word:
    def __init__(self, text):
        self.text = text

    def __or__(self, other):
        return self.text + " " + other.text


first_word = Word("Hello")
second_word = Word("Eduardo")
print("__or__:", first_word | second_word)  # __or__: Hello Eduardo
# Equivalent direct call: first_word.__or__(second_word)


# 4. __eq__: define what a == b compares.
# Input: another object. Output: bool for Tickets; NotImplemented otherwise.
class Ticket:
    def __init__(self, number):
        self.number = number

    def __eq__(self, other):
        # Let Python handle comparison with an unrelated type.
        if not isinstance(other, Ticket):
            return NotImplemented
        return self.number == other.number


first_ticket = Ticket(42)
second_ticket = Ticket(42)
third_ticket = Ticket(99)
print("__eq__:", first_ticket == second_ticket)  # __eq__: True
print("__eq__:", first_ticket == third_ticket)   # __eq__: False
# Equivalent direct call for Tickets: first_ticket.__eq__(second_ticket)


# 5. __len__: define the length reported by len(object).
# No extra input. Output: a nonnegative int.
class Basket:
    def __init__(self, fruits):
        self.fruits = fruits

    def __len__(self):
        return len(self.fruits)


basket = Basket(["apple", "banana"])
print("__len__:", len(basket))  # __len__: 2
# Equivalent direct call: basket.__len__()


# 6. __getitem__: define what object[index] returns.
# Input here: an integer index. Output here: a fruit name (str).
class FruitList:
    def __init__(self, fruits):
        self.fruits = fruits

    def __getitem__(self, index):
        return self.fruits[index]


fruits = FruitList(["apple", "banana"])
print("__getitem__:", fruits[0])  # __getitem__: apple
print("__getitem__:", fruits[1])  # __getitem__: banana
# Equivalent direct call: fruits.__getitem__(0)


# 7. __str__: define the readable text returned by str(object).
# No extra input. Output: str. print(object) also uses this representation.
class Product:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return "Product: " + self.name


product = Product("Coffee")
print("__str__:", str(product))  # __str__: Product: Coffee
# Equivalent direct call: product.__str__()


# 8. __call__: let an object be called like a function.
# Input: a name (str). Output: a greeting (str).
class Greeter:
    def __call__(self, name):
        return "Hello " + name


greeter = Greeter()                    # Create the object.
print("__call__:", greeter("Eduardo"))  # __call__: Hello Eduardo
# Equivalent direct call: greeter.__call__("Eduardo")


# General idea:
# Python syntax -> special method -> behavior we defined in the class.
# Prefer the normal syntax in application code; direct calls above explain it.
# Python generally looks up these special methods on the object's class.
# For binary operators, reflected methods may also participate; these examples
# show the simple case where the left object's method handles the operation.

# Exercise: change Basket.__len__ to return 100, then run the file again.
# Question: will len(basket) count the fruits or return 100? Explain why.
