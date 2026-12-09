class Connection:

    def __enter__(self):
        print("Connected")
        return self

    def __exit__(self, exc_type, exc_value, traceback):

        if exc_type is not None:
            print("Error type:", exc_type)
            print("Error message:", exc_value)

        print("Disconnected")

        return False


with Connection():
    count = 0

    while count < 10:
        count += 1

        print("Count:", count)

        if count == 5:
            raise ValueError("Something went wrong!")


print("Program continues")