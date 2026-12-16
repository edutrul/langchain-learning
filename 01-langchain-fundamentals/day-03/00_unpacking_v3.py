def demo(**kwargs):
    print(kwargs)
    print(len(kwargs))


config = {
    "name": "Eduardo",
    "age": 35,
}

demo(**config)
demo(config=config)