def demo(*args, **kwargs): # *args is tuple and **kwargs is dict

    # for iterating and use the index we have to use enumerate for tuple
    for index, value in enumerate(args):
        print(index, value)

    # for iterating and use the index for dic we use .items()
    for key, value in kwargs.items():
        print(key, value)


demo(4, 5, 6, name="Eduardo", age=35)