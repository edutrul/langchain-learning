def show_user(**kwargs):
    print(kwargs["name"])
    print(kwargs["country"])


show_user(
    name="Eduardo",
    country="Peru",
)