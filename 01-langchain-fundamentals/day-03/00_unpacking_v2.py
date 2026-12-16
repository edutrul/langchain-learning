def demo(*args):
    print(args)
    print(len(args))


numbers = (4, 5, 6)

demo(numbers)
demo(*numbers)