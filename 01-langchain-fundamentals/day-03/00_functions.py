def outer():

    def inner():
        print("Hello from inner")

    print("Hello from outer")
    inner()


outer()