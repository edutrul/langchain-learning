def introduce(name, **kwargs):
    print(name)
    print(kwargs)
    print(kwargs.get('metadata'), 'Metadata not defined.')


def getMessage(**kwargs):
    return kwargs


introduce(
    name="Luis",
    country="Peru",
    profession="Developer"
)


introduce(
    name="Eduardo",
    country="Peru",
    profession="Developer",
    metadata={"age": 30, "city": "Lima"}

)

print (getMessage(country="peru", city="lima"))

print (getMessage(country="peru", city="lima")['country'])
print (getMessage(country="peru", city="lima")['city'])
