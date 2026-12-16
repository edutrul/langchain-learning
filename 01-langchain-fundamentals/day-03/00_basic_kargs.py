from dataclasses import dataclass
from typing import Any


@dataclass
class Person:
    name: str
    def introduce(self, **kwargs) -> str:
        whole_introduction = f"{self.name}'s doing a self-introduction"
        additional_information = kwargs.get('additional_information', '')
        whole_introduction += f"\n  |--- Extra info: {additional_information}" if additional_information else ""
        return whole_introduction

person = Person("Eduardo")

print(person.introduce())

# -- Additional information about a person

person_b = Person("Lucho")
additional_information = {"handsome": True, "is_single": True}
print(person_b.introduce(additional_information=additional_information))