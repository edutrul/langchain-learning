from typing import Annotated

age: Annotated[int, "Age of the person"] = 30

print(age)
print(type(age))