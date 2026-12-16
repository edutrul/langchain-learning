class Animal:
    pass


class Dog(Animal):
    pass


class Cat(Animal):
    pass


def create_animals(
    # this is a tuple with type of Animal (or sub class of Animal) and ... means the rest are Animals or subclass.
    animals: tuple[type[Animal], ...]
):
    for animal_class in animals:
        animal = animal_class()
        print(type(animal).__name__)
    print("")


create_animals((Dog, Cat))      # ✅
create_animals((Dog,))          # ✅
create_animals((Dog, Cat, Dog)) # ✅
create_animals((Dog(), Cat()))  # ❌ Esperaba clases