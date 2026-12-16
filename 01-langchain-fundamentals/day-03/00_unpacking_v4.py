def demo(*args, **kwargs):
    print(args)
    print(kwargs)


config = {
    "name": "Eduardo",
    "age": 35,
}

demo(config)

demo(*config)

demo(**config)


demo(*config.keys())

demo(*config.values())

demo(*config.items())

demo(*config, **config)